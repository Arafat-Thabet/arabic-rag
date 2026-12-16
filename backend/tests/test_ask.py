from unittest.mock import patch

import pytest

from apps.documents.models import Chunk, Document
from apps.qa.models import QueryLog
from apps.qa.services.retrieval import NO_MATCH_MESSAGE

pytestmark = pytest.mark.django_db
VECTOR = [1.0] + [0.0] * 383


def plant_chunk(text):
    document = Document.objects.create(
        filename="اجازات-سنوية.md",
        title="الإجازات السنوية",
        body=text,
        content_hash="a" * 64,
    )
    return Chunk.objects.create(document=document, position=0, text=text, embedding=VECTOR)


@patch("apps.qa.services.retrieval.encode_query", return_value=VECTOR)
def test_ask_returns_503_when_index_is_empty(mock_encode, reader, authenticate):
    response = authenticate(reader).post(
        "/api/ask/", {"question": "كم يوم إجازة سنوية؟"}, format="json"
    )
    assert response.status_code == 503
    mock_encode.assert_not_called()


@patch("apps.qa.services.answering.generate_answer", return_value=None)
@patch("apps.qa.services.retrieval.encode_query", return_value=VECTOR)
def test_ask_returns_404_when_lexical_gate_fails(
    mock_encode, mock_generate, reader, authenticate
):
    plant_chunk("إجراءات أمن المعلومات وكلمات المرور داخل الشبكة")
    response = authenticate(reader).post(
        "/api/ask/", {"question": "كم يوم إجازة سنوية؟"}, format="json"
    )
    assert response.status_code == 404
    assert response.data["detail"] == NO_MATCH_MESSAGE
    mock_generate.assert_not_called()
    assert QueryLog.objects.get().source_file is None


@patch("apps.qa.services.answering.generate_answer", return_value=None)
@patch("apps.qa.services.retrieval.encode_query", return_value=VECTOR)
def test_ask_returns_excerpt_and_source_filename(
    mock_encode, mock_generate, reader, authenticate
):
    plant_chunk("يحصل الموظف الدائم على ثلاثين يوماً من الإجازة السنوية المدفوعة.")
    response = authenticate(reader).post(
        "/api/ask/", {"question": "كم يوم إجازة سنوية للموظف؟"}, format="json"
    )
    assert response.status_code == 200
    assert response.data["source"] == "اجازات-سنوية.md"
    assert response.data["source_file"] == "اجازات-سنوية.md"
    assert response.data["score"] >= 0.45
    assert "ثلاثين" in response.data["answer"]
    assert "المصدر: اجازات-سنوية.md" in response.data["answer"]
    assert QueryLog.objects.get().source_file == "اجازات-سنوية.md"


@patch("apps.qa.services.answering.generate_answer", return_value="يحق للموظف إجازة سنوية مدفوعة.")
@patch("apps.qa.services.retrieval.encode_query", return_value=VECTOR)
def test_ask_appends_source_to_generated_answer(
    mock_encode, mock_generate, reader, authenticate
):
    plant_chunk("يحصل الموظف الدائم على ثلاثين يوماً من الإجازة السنوية المدفوعة.")
    response = authenticate(reader).post(
        "/api/ask/", {"question": "كم يوم إجازة سنوية للموظف؟"}, format="json"
    )
    assert response.status_code == 200
    assert response.data["answer"].endswith("المصدر: اجازات-سنوية.md")
