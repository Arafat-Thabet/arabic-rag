from pathlib import Path

from rest_framework import serializers

from .models import Document


class DocumentSerializer(serializers.ModelSerializer):
    uploaded_by = serializers.EmailField(source="uploaded_by.email", read_only=True)
    chunk_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Document
        fields = (
            "id",
            "filename",
            "title",
            "uploaded_by",
            "chunk_count",
            "created_at",
            "updated_at",
        )


class DocumentUploadSerializer(serializers.Serializer):
    file = serializers.FileField()
    title = serializers.CharField(max_length=255, required=False, allow_blank=True)

    def validate_file(self, uploaded_file):
        filename = Path(uploaded_file.name).name
        if filename != uploaded_file.name or Path(filename).suffix.lower() not in {".md", ".txt"}:
            raise serializers.ValidationError("Only .md and .txt files are supported.")
        uploaded_file.name = filename
        return uploaded_file

    def validate(self, attrs):
        uploaded_file = attrs["file"]
        try:
            body = uploaded_file.read().decode("utf-8-sig").strip()
        except UnicodeDecodeError as exc:
            raise serializers.ValidationError({"file": "The file must be UTF-8 encoded."}) from exc
        finally:
            uploaded_file.seek(0)
        if not body:
            raise serializers.ValidationError({"file": "The file must not be empty."})
        attrs["body"] = body
        return attrs


class ReindexSerializer(serializers.Serializer):
    files = serializers.ListField(
        child=serializers.CharField(max_length=255),
        required=False,
        allow_empty=True,
    )

    def validate_files(self, filenames):
        cleaned = []
        for filename in filenames:
            filename = filename.strip()
            if not filename or Path(filename).name != filename:
                raise serializers.ValidationError("Filenames must not contain paths.")
            if Path(filename).suffix.lower() not in {".md", ".txt"}:
                raise serializers.ValidationError("Only .md and .txt files are supported.")
            cleaned.append(filename)
        return list(dict.fromkeys(cleaned))
