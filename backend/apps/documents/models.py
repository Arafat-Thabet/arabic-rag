from django.conf import settings
from django.db import models
from pgvector.django import HnswIndex, VectorField


class Document(models.Model):
    filename = models.CharField(max_length=255, unique=True)
    title = models.CharField(max_length=255, blank=True)
    body = models.TextField()
    content_hash = models.CharField(max_length=64)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="uploaded_documents",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("filename",)

    def __str__(self):
        return self.filename


class Chunk(models.Model):
    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name="chunks",
    )
    position = models.PositiveIntegerField()
    text = models.TextField()
    embedding = VectorField(dimensions=384)

    class Meta:
        ordering = ("document_id", "position")
        constraints = [
            models.UniqueConstraint(
                fields=("document", "position"),
                name="unique_chunk_position",
            )
        ]
        indexes = [
            models.Index(fields=("document",), name="chunk_document_idx"),
            HnswIndex(
                name="chunk_embedding_hnsw",
                fields=("embedding",),
                opclasses=("vector_cosine_ops",),
            ),
        ]

    def __str__(self):
        return f"{self.document.filename}#{self.position}"
