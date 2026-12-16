from unittest.mock import patch

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.accounts.models import User

pytestmark = pytest.mark.django_db


def test_token_login_and_me(api_client, reader):
    response = api_client.post(
        "/api/auth/token/",
        {"email": reader.email, "password": "Strong-pass-123"},
        format="json",
    )
    assert response.status_code == 200
    assert response.data["access"]
    assert response.data["refresh"]

    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
    me = api_client.get("/api/auth/me/")
    assert me.status_code == 200
    assert me.data["email"] == reader.email
    assert me.data["role"] == User.Role.READER


def test_inactive_user_cannot_obtain_token(api_client, user_factory):
    user_factory("inactive@example.com", is_active=False)
    response = api_client.post(
        "/api/auth/token/",
        {"email": "inactive@example.com", "password": "Strong-pass-123"},
        format="json",
    )
    assert response.status_code == 401


def test_health_is_public(api_client):
    response = api_client.get("/api/health/")
    assert response.status_code == 200
    assert response.data["status"] == "ok"
    assert response.data["indexed"] is False


def test_reader_cannot_upload_or_create_users(reader, authenticate):
    client = authenticate(reader)
    upload = SimpleUploadedFile("policy.txt", "نص السياسة".encode("utf-8"))
    assert client.post("/api/documents/", {"file": upload}, format="multipart").status_code == 403
    assert client.post(
        "/api/users/",
        {"email": "new@example.com", "password": "Strong-pass-123", "role": "reader"},
        format="json",
    ).status_code == 403


@patch("apps.documents.services.encode_passages", return_value=[[1.0] + [0.0] * 383])
def test_editor_can_upload_but_cannot_create_users(mock_encode, editor, authenticate):
    client = authenticate(editor)
    upload = SimpleUploadedFile("policy.txt", "نص السياسة".encode("utf-8"))
    response = client.post("/api/documents/", {"file": upload}, format="multipart")
    assert response.status_code == 201
    assert response.data["filename"] == "policy.txt"
    assert response.data["chunk_count"] == 1

    response = client.post(
        "/api/users/",
        {"email": "new@example.com", "password": "Strong-pass-123", "role": "reader"},
        format="json",
    )
    assert response.status_code == 403


def test_admin_can_create_update_and_deactivate_users(admin, reader, authenticate):
    client = authenticate(admin)
    response = client.post(
        "/api/users/",
        {
            "email": "new@example.com",
            "password": "Strong-pass-123",
            "role": "editor",
            "is_active": True,
        },
        format="json",
    )
    assert response.status_code == 201
    user_id = response.data["id"]

    response = client.patch(
        f"/api/users/{user_id}/",
        {"role": "reader", "is_active": False},
        format="json",
    )
    assert response.status_code == 200
    assert response.data["role"] == "reader"
    assert response.data["is_active"] is False


def test_document_names_are_available_to_readers(reader, authenticate):
    response = authenticate(reader).get("/api/documents/")
    assert response.status_code == 200
    assert response.data["count"] == 0
    assert response.data["results"] == []
