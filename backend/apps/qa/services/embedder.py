from __future__ import annotations

import threading
from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from sentence_transformers import SentenceTransformer

MODEL_NAME = "intfloat/multilingual-e5-small"

_embedder: SentenceTransformer | None = None
_embedder_lock = threading.Lock()


def get_embedder() -> SentenceTransformer:
    """Return the process-wide model, loading it only on first use."""
    global _embedder
    if _embedder is None:
        with _embedder_lock:
            if _embedder is None:
                from sentence_transformers import SentenceTransformer

                _embedder = SentenceTransformer(MODEL_NAME)
    return _embedder


def encode_query(text: str) -> list[float]:
    embedding = get_embedder().encode(
        f"query: {text}",
        normalize_embeddings=True,
    )
    return cast(list[float], embedding.tolist())


def encode_passages(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    embeddings = get_embedder().encode(
        [f"passage: {text}" for text in texts],
        normalize_embeddings=True,
    )
    return cast(list[list[float]], embeddings.tolist())
