from __future__ import annotations

import os
from typing import Any

from .embedder import encode_query
from .lexical_gate import passes_lexical_gate
from .vector_search import search_chunks

NO_MATCH_MESSAGE = (
    "لم أجد في سياسات الشركة ما يجيب عن هذا السؤال. أعد الصياغة أو اختر أحد الأمثلة."
)
DEFAULT_MIN_RETRIEVAL_SCORE = 0.45


def retrieve_chunks(question: str, limit: int = 3) -> list[Any]:
    """Retrieve the top chunks only when the best hit passes both gates."""
    question = question.strip()
    if not question:
        return []

    chunks = search_chunks(encode_query(question), limit=limit)
    if not chunks:
        return []

    best = chunks[0]
    score = getattr(best, "score", None)
    if score is None:
        return []
    if not passes_lexical_gate(question, str(getattr(best, "text", "") or "")):
        return []

    minimum_score = float(
        os.getenv("SANAD_MIN_RETRIEVAL_SCORE", str(DEFAULT_MIN_RETRIEVAL_SCORE))
    )
    if score < minimum_score:
        return []
    return chunks


retrieve_relevant_chunks = retrieve_chunks
