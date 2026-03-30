"""
Fast in-process text embeddings using sentence-transformers.

Replaces the previous Ollama HTTP approach which made a separate network
call per chunk (causing 15-minute ingestion times).

Model: all-MiniLM-L6-v2 — tiny (80 MB), 384-dim, CPU-friendly, ~1 s/100 chunks.
The model is loaded once at import time and reused for all subsequent calls.
"""
from __future__ import annotations
from app.logger import get_logger

log = get_logger("embedding")

# ── Lazy-load model once ──────────────────────────────────────────────────────
_model = None

def _get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        log.info("Loading sentence-transformers model (first time only)…")
        _model = SentenceTransformer("all-MiniLM-L6-v2")
        log.info("Embedding model ready.")
    return _model


# ── Public API ────────────────────────────────────────────────────────────────
def get_embedding(text: str) -> list[float]:
    """Return a 384-dim float embedding for a single text string."""
    model = _get_model()
    vec = model.encode(text, normalize_embeddings=True)
    return vec.tolist()


def get_embeddings_batch(texts: list[str]) -> list[list[float]]:
    """
    Encode a batch of texts at once (much faster than calling get_embedding() in a loop).
    Returns a list of 384-dim float embeddings.
    """
    if not texts:
        return []
    model = _get_model()
    vecs = model.encode(texts, batch_size=64, normalize_embeddings=True, show_progress_bar=False)
    return [v.tolist() for v in vecs]
