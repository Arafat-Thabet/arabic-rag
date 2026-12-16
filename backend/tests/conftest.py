import pytest
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

from apps.accounts.models import User


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user_factory(db):
    def create(email, role=User.Role.READER, password="Strong-pass-123", **kwargs):
        return User.objects.create_user(
            email=email,
            role=role,
            password=password,
            **kwargs,
        )

    return create


@pytest.fixture
def reader(user_factory):
    return user_factory("reader@example.com")


@pytest.fixture
def editor(user_factory):
    return user_factory("editor@example.com", role=User.Role.EDITOR)


@pytest.fixture
def admin(user_factory):
    return user_factory("admin@example.com", role=User.Role.ADMIN)


@pytest.fixture
def authenticate(api_client):
    def login(user):
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {AccessToken.for_user(user)}")
        return api_client

    return login
