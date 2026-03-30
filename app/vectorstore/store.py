"""
ChromaDB-backed vector store with hybrid search (semantic + BM25 keyword).
"""
import os
import re
import chromadb
from chromadb.config import Settings

from app.config import CHROMA_PATH, CHROMA_COLLECTION
from app.logger import get_logger

log = get_logger("vectorstore")


def _tokenize(text: str) -> list[str]:
    """Simple whitespace + punctuation tokenizer for BM25."""
    return re.findall(r"\w+", text.lower())


class VectorStore:
    def __init__(self, load_existing: bool = True):
        self._client = chromadb.PersistentClient(
            path=CHROMA_PATH,
            settings=Settings(anonymized_telemetry=False),
        )
        self._col = self._client.get_or_create_collection(
            name=CHROMA_COLLECTION,
            metadata={"hnsw:space": "cosine"},
        )
        log.info("VectorStore ready — collection '%s' (%d docs)",
                 CHROMA_COLLECTION, self._col.count())

        # BM25 index — lazy-built on first hybrid_search call
        self._bm25 = None
        self._bm25_docs: list[dict] = []

    # ── Ingestion ─────────────────────────────────────────────────────────────
    def add(self, chunks: list[dict]) -> None:
        """
        chunks: list of {"text": str, "page": int, "source": str, "section_header": str}
        Embeds all chunks in a single batch call (fast).
        """
        from app.llm.embedding import get_embeddings_batch

        texts, metas, ids = [], [], []
        for i, chunk in enumerate(chunks):
            text = chunk["text"].strip()
            if not text:
                continue
            doc_id = f"{chunk.get('source','doc')}__p{chunk.get('page',0)}__c{i}"
            ids.append(doc_id)
            texts.append(text)
            metas.append({
                "page":           str(chunk.get("page", 0)),
                "source":         str(chunk.get("source", "")),
                "section_header": str(chunk.get("section_header", "")),
            })

        if not ids:
            return

        log.info("Embedding %d chunks (batch)…", len(ids))
        embeddings = get_embeddings_batch(texts)

        self._col.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metas,
        )
        log.info("Upserted %d chunks into ChromaDB", len(ids))

        # Invalidate BM25 cache so it rebuilds on next search
        self._bm25 = None

    # ── Semantic (vector) search ──────────────────────────────────────────────
    def search(self, query: str, top_k: int = 4,
               max_distance: float = 0.60, where: dict = None) -> list[dict]:
        """
        Returns top-k semantically similar chunks whose cosine distance ≤ max_distance.
        """
        from app.llm.embedding import get_embedding

        if self._col.count() == 0:
            return []

        q_emb = get_embedding(query)
        kwargs = {
            "query_embeddings": [q_emb],
            "n_results": min(top_k, self._col.count()),
            "include": ["documents", "metadatas", "distances"]
        }
        if where:
            kwargs["where"] = where

        results = self._col.query(**kwargs)

        output = []
        docs      = results["documents"][0]
        metas     = results["metadatas"][0]
        distances = results["distances"][0]

        for doc, meta, dist in zip(docs, metas, distances):
            if dist <= max_distance:
                output.append({"text": doc, "distance": round(dist, 4), **meta})
            else:
                log.debug("RAG: dropped chunk (dist=%.3f > %.2f): %s…",
                          dist, max_distance, doc[:60])

        log.info("Vector search: %d/%d passed threshold (max_distance=%.2f)",
                 len(output), len(docs), max_distance)
        return output

    # ── BM25 keyword search ──────────────────────────────────────────────────
    def _build_bm25_index(self, where: dict = None) -> None:
        """Build/rebuild the BM25 index from all stored documents."""
        try:
            from rank_bm25 import BM25Okapi
        except ImportError:
            log.warning("rank-bm25 not installed — BM25 search disabled")
            return

        if self._col.count() == 0:
            self._bm25 = None
            self._bm25_docs = []
            return

        kwargs = {"include": ["documents", "metadatas"]}
        if where:
            kwargs["where"] = where

        data = self._col.get(**kwargs)
        docs = data["documents"]
        metas = data["metadatas"]

        self._bm25_docs = []
        tokenized_corpus = []

        for doc, meta in zip(docs, metas):
            self._bm25_docs.append({"text": doc, **meta})
            tokenized_corpus.append(_tokenize(doc))

        if tokenized_corpus:
            self._bm25 = BM25Okapi(tokenized_corpus)
            log.info("BM25 index built with %d documents", len(tokenized_corpus))
        else:
            self._bm25 = None

    def bm25_search(self, query: str, top_k: int = 10, where: dict = None) -> list[dict]:
        """Keyword search using BM25 (Okapi). Returns top_k matches with scores."""
        # Rebuild if needed
        if self._bm25 is None:
            self._build_bm25_index(where)

        if self._bm25 is None or not self._bm25_docs:
            return []

        tokens = _tokenize(query)
        scores = self._bm25.get_scores(tokens)

        # Pair scores with docs, sort descending
        scored = sorted(
            zip(scores, self._bm25_docs),
            key=lambda x: x[0],
            reverse=True,
        )

        results = []
        for score, doc in scored[:top_k]:
            if score > 0:
                results.append({**doc, "bm25_score": round(float(score), 4)})

        log.info("BM25 search: %d results for: %s", len(results), query[:60])
        return results

    # ── Hybrid search (vector + BM25 with RRF) ──────────────────────────────
    def hybrid_search(
        self,
        query: str,
        top_k: int = 10,
        max_distance: float = 0.60,
        where: dict = None,
        rrf_k: int = 60,
    ) -> list[dict]:
        """
        Combine semantic vector search and BM25 keyword search using
        Reciprocal Rank Fusion (RRF).

        RRF score = Σ 1 / (k + rank_i) across retrieval systems.
        Higher k dampens the effect of rank position.
        """
        # Get results from both systems
        vector_results = self.search(query, top_k=top_k, max_distance=max_distance, where=where)
        bm25_results = self.bm25_search(query, top_k=top_k, where=where)

        if not vector_results and not bm25_results:
            return []

        # Build RRF scores keyed by text content (dedup key)
        rrf_scores: dict[str, float] = {}
        result_map: dict[str, dict] = {}

        for rank, r in enumerate(vector_results):
            key = r["text"][:200]  # Use first 200 chars as dedup key
            rrf_scores[key] = rrf_scores.get(key, 0) + 1.0 / (rrf_k + rank + 1)
            result_map[key] = r

        for rank, r in enumerate(bm25_results):
            key = r["text"][:200]
            rrf_scores[key] = rrf_scores.get(key, 0) + 1.0 / (rrf_k + rank + 1)
            if key not in result_map:
                result_map[key] = r

        # Sort by fused score
        sorted_keys = sorted(rrf_scores, key=rrf_scores.get, reverse=True)

        final = []
        for key in sorted_keys[:top_k]:
            entry = result_map[key].copy()
            entry["rrf_score"] = round(rrf_scores[key], 6)
            final.append(entry)

        log.info("Hybrid search: %d vector + %d BM25 → %d fused results",
                 len(vector_results), len(bm25_results), len(final))
        return final

    # ── Utility ───────────────────────────────────────────────────────────────
    def count(self) -> int:
        return self._col.count()

    def list_sources(self) -> list[str]:
        if self._col.count() == 0:
            return []
        data = self._col.get(include=["metadatas"])
        sources = {m.get("source", "unknown") for m in data["metadatas"]}
        return sorted(sources)

    # keep old API compatibility
    def save(self) -> None:
        pass   # ChromaDB auto-persists

