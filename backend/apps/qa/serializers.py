from rest_framework import serializers

from .models import QueryLog


class AskSerializer(serializers.Serializer):
    question = serializers.CharField(max_length=4000, trim_whitespace=True)

    def validate_question(self, question):
        if not question.strip():
            raise serializers.ValidationError("Question must not be empty.")
        return question.strip()


class QueryLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = QueryLog
        fields = ("id", "question", "source_file", "latency_ms", "created_at")
