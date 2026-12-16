from time import monotonic

from django.db import connection
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsReader
from apps.documents.models import Chunk

from .models import QueryLog
from .serializers import AskSerializer, QueryLogSerializer
from .services.answering import NoMatchError, answer_question
from .services.retrieval import NO_MATCH_MESSAGE


class AskView(APIView):
    permission_classes = (IsReader,)

    def post(self, request):
        serializer = AskSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        question = serializer.validated_data["question"]
        started = monotonic()

        if not Chunk.objects.exists():
            return Response(
                {"detail": "لا توجد مستندات مفهرسة بعد. اطلب من المحرر إعادة بناء الفهرس."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        try:
            result = answer_question(question)
        except NoMatchError:
            QueryLog.objects.create(
                user=request.user,
                question=question,
                source_file=None,
                latency_ms=max(0, round((monotonic() - started) * 1000)),
            )
            return Response(
                {"detail": NO_MATCH_MESSAGE},
                status=status.HTTP_404_NOT_FOUND,
            )

        latency_ms = max(0, round((monotonic() - started) * 1000))
        query_log = QueryLog.objects.create(
            user=request.user,
            question=question,
            source_file=result["source_file"],
            latency_ms=latency_ms,
        )
        return Response(
            {
                **result,
                "source": result["source_file"],
                "latency_ms": latency_ms,
                "query_id": query_log.id,
            }
        )


class QueryHistoryView(ListAPIView):
    serializer_class = QueryLogSerializer
    permission_classes = (IsReader,)

    def get_queryset(self):
        return QueryLog.objects.filter(user=self.request.user)


class HealthView(APIView):
    permission_classes = (AllowAny,)
    authentication_classes = ()

    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
            indexed = Chunk.objects.exists()
        except Exception:
            return Response(
                {"status": "error", "database": "unavailable", "indexed": False},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response({"status": "ok", "database": "ok", "indexed": indexed})
