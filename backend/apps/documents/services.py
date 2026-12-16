import hashlib
from pathlib import Path

from django.conf import settings
from django.db import transaction
from django.db.models import Count

from apps.qa.services.chunker import chunk_text
from apps.qa.services.embedder import encode_passages

from .models import Chunk, Document


class DocumentAlreadyExists(Exception):
    pass


class UnknownDocument(Exception):
    def __init__(self, filenames):
        self.filenames = filenames
        super().__init__(", ".join(filenames))


def content_hash(body):
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def document_title(filename, body):
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            title = stripped.lstrip("#").strip()
            if title:
                return title[:255]
    return Path(filename).stem[:255]


def list_documents():
    return Document.objects.annotate(chunk_count=Count("chunks"))


def upload_document(*, filename, body, title="", uploaded_by=None):
    if Document.objects.filter(filename=filename).exists():
        raise DocumentAlreadyExists(filename)
    document = Document.objects.create(
        filename=filename,
        title=title.strip() or document_title(filename, body),
        body=body,
        content_hash=content_hash(body),
        uploaded_by=uploaded_by,
    )
    result = reindex_document(document)
    return document, result


def reindex_document(document):
    digest = content_hash(document.body)
    if document.content_hash == digest and document.chunks.exists():
        return {
            "filename": document.filename,
            "chunks": document.chunks.count(),
            "skipped": True,
        }

    texts = chunk_text(document.body)
    embeddings = encode_passages(texts) if texts else []

    with transaction.atomic():
        document.chunks.all().delete()
        chunks = [
            Chunk(
                document=document,
                position=position,
                text=text,
                embedding=embedding,
            )
            for position, (text, embedding) in enumerate(zip(texts, embeddings))
        ]
        Chunk.objects.bulk_create(chunks)
        document.content_hash = digest
        document.save(update_fields=("content_hash", "updated_at"))

    return {
        "filename": document.filename,
        "chunks": len(chunks),
        "skipped": False,
    }


def _source_files(filenames):
    requested = set(filenames) if filenames is not None else None
    stored = {document.filename: document for document in Document.objects.all()}
    sources = {}

    for filename, document in stored.items():
        if requested is not None or document.uploaded_by_id is not None:
            if requested is None or filename in requested:
                sources[filename] = (document.body, document.title)

    docs_dir = Path(settings.SANAD_DOCS_DIR)
    paths = []
    if docs_dir.exists():
        for pattern in ("*.md", "*.txt"):
            paths.extend(docs_dir.glob(pattern))

    for path in sorted(paths, key=lambda item: item.name):
        if requested is not None and path.name not in requested:
            continue
        body = path.read_text(encoding="utf-8-sig").strip()
        if body:
            sources[path.name] = (body, "")

    if requested is not None:
        missing = sorted(requested - sources.keys())
        if missing:
            raise UnknownDocument(missing)
    return sources


def reindex_documents(filenames=None):
    sources = _source_files(filenames)
    results = []

    for filename in sorted(sources):
        body, supplied_title = sources[filename]
        document = Document.objects.filter(filename=filename).first()
        title = supplied_title or document_title(filename, body)
        if document is None:
            document = Document.objects.create(
                filename=filename,
                title=title,
                body=body,
                content_hash=content_hash(body),
            )
        elif document.body != body or document.title != title:
            document.body = body
            document.title = title
            document.save(update_fields=("body", "title", "updated_at"))
        results.append(reindex_document(document))

    return {
        "files": len(results),
        "indexed": sum(not result["skipped"] for result in results),
        "skipped": sum(result["skipped"] for result in results),
        "chunks": sum(result["chunks"] for result in results),
        "results": results,
    }
