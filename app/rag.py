import time
import hashlib
from collections import OrderedDict
from app.vectorstore.store import VectorStore
from flashrank import Ranker, RerankRequest
from app.logger import get_logger

log = get_logger("rag")

vector_store = VectorStore(load_existing=True)
ranker = Ranker(model_name="ms-marco-TinyBERT-L-2-v2")


# ── LRU Cache for RAG retrieval ──────────────────────────────────────────────

class _RAGCache:
    """Simple LRU cache with TTL for RAG results."""

    def __init__(self, max_size: int = 50, ttl_seconds: int = 300):
        self._cache: OrderedDict[str, tuple[float, list]] = OrderedDict()
        self._max_size = max_size
        self._ttl = ttl_seconds
        self._last_doc_count = 0  # track doc additions for invalidation

    def _make_key(self, query: str, source_filter: list[str] | None) -> str:
        raw = f"{query}||{'|'.join(sorted(source_filter)) if source_filter else ''}"
        return hashlib.md5(raw.encode()).hexdigest()

    def get(self, query: str, source_filter: list[str] | None) -> list | None:
        # Invalidate entire cache if document count changed
        current_count = vector_store.count()
        if current_count != self._last_doc_count:
            self._cache.clear()
            self._last_doc_count = current_count
            return None

        key = self._make_key(query, source_filter)
        if key not in self._cache:
            return None

        ts, results = self._cache[key]
        if time.time() - ts > self._ttl:
            del self._cache[key]
            return None

        # Move to end (most recently used)
        self._cache.move_to_end(key)
        log.info("RAG cache HIT for query: %s", query[:50])
        return results

    def put(self, query: str, source_filter: list[str] | None, results: list):
        key = self._make_key(query, source_filter)
        self._cache[key] = (time.time(), results)
        self._cache.move_to_end(key)
        self._last_doc_count = vector_store.count()

        # Evict oldest if over limit
        while len(self._cache) > self._max_size:
            self._cache.popitem(last=False)


_rag_cache = _RAGCache()


def retrieve_context(
    query: str,
    top_k: int = 10,
    rerank_top_k: int = 3,
    source_filter: list[str] | None = None,
) -> list[dict]:
    """
    Retrieve relevant context using hybrid search (vector + BM25) + reranking.
    source_filter: optional list of document filenames to scope the search.
    Results are cached for 5 minutes (invalidated when new docs are added).
    """
    # Check cache first
    cached = _rag_cache.get(query, source_filter)
    if cached is not None:
        return cached

    t0 = time.perf_counter()

    # Build where clause for document-scoped queries
    where_clause = None
    if source_filter:
        if len(source_filter) == 1:
            where_clause = {"source": source_filter[0]}
        else:
            where_clause = {"source": {"$in": source_filter}}

    # 1. Hybrid search: vector + BM25 with Reciprocal Rank Fusion
    results = vector_store.hybrid_search(
        query, top_k=top_k, where=where_clause,
    )

    # Fallback for generic queries that got filtered by distance threshold
    if not results:
        query_lower = query.lower()
        generic_keywords = ["pdf", "document", "file", "summarize", "summary", "about", "context"]

        needs_fallback = any(kw in query_lower for kw in generic_keywords)
        target_sources = source_filter or []

        if not target_sources:
            for src in vector_store.list_sources():
                src_clean = src.lower().replace(".pdf", "").replace("_", " ")
                if src_clean in query_lower.replace("_", " ") or src.lower() in query_lower:
                    needs_fallback = True
                    target_sources = [src]
                    break

        if needs_fallback or source_filter:
            log.info("Generic/Document query — retrying with max_distance=1.0")
            fallback_where = None
            if target_sources:
                fallback_where = {"source": target_sources[0]} if len(target_sources) == 1 else {"source": {"$in": target_sources}}
            results = vector_store.search(
                query, top_k=rerank_top_k, max_distance=1.0, where=fallback_where,
            )

    if not results:
        return []

    # 2. Record pre-rerank order for debug
    pre_rerank_sources = [
        f"{r.get('source', '?')}:p{r.get('page', '?')}" for r in results
    ]

    # 3. Prepare payload for FlashRank reranker
    passages = []
    for r in results:
        passages.append({
            "id": f"{r.get('source', '')}_{r.get('page', '')}",
            "text": r["text"],
            "meta": r,
        })

    # 4. Rerank
    try:
        rerankrequest = RerankRequest(query=query, passages=passages)
        reranked_results = ranker.rerank(rerankrequest)

        final_results = []
        rerank_scores = []
        for r in reranked_results[:rerank_top_k]:
            meta = r.get("meta", {})
            score = round(float(r.get("score", 0)), 4)
            rerank_scores.append(score)
            final_results.append({
                "text": r["text"],
                "source": meta.get("source", "Unknown"),
                "page": meta.get("page", 0),
                "rerank_score": score,
            })

        latency_ms = round((time.perf_counter() - t0) * 1000, 1)
        log.info("RAG pipeline: %d results in %.1fms", len(final_results), latency_ms)

        # Attach debug metadata to the first result for downstream consumption
        if final_results:
            final_results[0]["_debug"] = {
                "pre_rerank_count": len(results),
                "pre_rerank_order": pre_rerank_sources[:6],
                "rerank_scores": rerank_scores,
                "latency_ms": latency_ms,
            }

        # Cache the results
        _rag_cache.put(query, source_filter, final_results)

        return final_results

    except Exception as e:
        log.warning("Flashrank failed, falling back to original order: %s", e)
        return results[:rerank_top_k]


