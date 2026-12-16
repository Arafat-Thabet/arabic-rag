from __future__ import annotations

from typing import Any

from django.db.models import F
from pgvector.django import CosineDistance


def search_chunks(question_embedding: list[float], limit: int = 3) -> list[Any]:
    """Return the nearest chunks with their cosine similarity scores."""
    from apps.documents.models import Chunk

    queryset = (
        Chunk.objects.select_related("document")
        .annotate(distance=CosineDistance("embedding", question_embedding))
        .annotate(score=1 - F("distance"))
        .order_by("distance")
    )
    return list(queryset[:limit])
