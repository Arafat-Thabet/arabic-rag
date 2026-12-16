from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsEditor, IsReader

from .models import Document
from .serializers import DocumentSerializer, DocumentUploadSerializer, ReindexSerializer
from .services import (
    DocumentAlreadyExists,
    UnknownDocument,
    list_documents,
    reindex_documents,
    upload_document,
)


class DocumentListCreateView(ListAPIView):
    serializer_class = DocumentSerializer

    def get_queryset(self):
        return list_documents()

    def get_permissions(self):
        if self.request.method == "POST":
            return (IsEditor(),)
        return (IsReader(),)


    def post(self, request):
        serializer = DocumentUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            document, result = upload_document(
                filename=serializer.validated_data["file"].name,
                body=serializer.validated_data["body"],
                title=serializer.validated_data.get("title", ""),
                uploaded_by=request.user,
            )
        except DocumentAlreadyExists:
            return Response(
                {"file": "A document with this filename already exists."},
                status=status.HTTP_409_CONFLICT,
            )
        data = DocumentSerializer(document, context={"request": request}).data
        data["chunk_count"] = result["chunks"]
        return Response(data, status=status.HTTP_201_CREATED)


class DocumentDeleteView(APIView):
    permission_classes = (IsEditor,)

    def delete(self, request, pk):
        document = Document.objects.filter(pk=pk).first()
        if document is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        document.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ReindexDocumentsView(APIView):
    permission_classes = (IsEditor,)

    def post(self, request):
        serializer = ReindexSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            result = reindex_documents(serializer.validated_data.get("files"))
        except UnknownDocument as exc:
            return Response(
                {"files": f"Unknown documents: {', '.join(exc.filenames)}"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(result)
