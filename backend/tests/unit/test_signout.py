"""Unit tests for POST /api/auth/signout and the session enforcement it relies on:
ending a session on sign-out (AC-007), and refusing a revoked or unknown session
token on any protected endpoint (AC-008 / NFR-002).
"""

import secrets

import pytest
from django.contrib.auth.hashers import make_password
from rest_framework.test import APIRequestFactory

from app.api.api import api_auth_signin, api_auth_signout, api_shelves
from app.models import AuthToken, User

factory = APIRequestFactory()


def _signed_in_token() -> str:
    pw = secrets.token_urlsafe(16)
    User.objects.create(email="alice@example.com", password_hash=make_password(pw))
    request = factory.post(
        "/api/auth/signin", {"email": "alice@example.com", "password": pw}, format="json"
    )
    response = api_auth_signin(request)
    return response.data["token"]


@pytest.mark.django_db
def test_ac007_signout_ends_the_session() -> None:
    tok = _signed_in_token()

    request = factory.post("/api/auth/signout", {"token": tok}, format="json")
    response = api_auth_signout(request)

    assert response.status_code == 200
    assert response.data["signed_out"] is True
    assert not AuthToken.objects.filter(key=tok).exists()


@pytest.mark.django_db
def test_ac007_signout_rejects_a_missing_token() -> None:
    request = factory.post("/api/auth/signout", {}, format="json")

    response = api_auth_signout(request)

    assert response.status_code == 400
    assert response.data["code"] == "token_required"


@pytest.mark.django_db
def test_ac008_signout_rejects_an_unknown_token() -> None:
    request = factory.post("/api/auth/signout", {"token": "expired-token-0001"}, format="json")

    response = api_auth_signout(request)

    assert response.status_code == 401
    assert response.data["code"] == "session_invalid"


@pytest.mark.django_db
def test_ac008_revoked_token_cannot_reach_a_protected_endpoint() -> None:
    tok = _signed_in_token()
    api_auth_signout(factory.post("/api/auth/signout", {"token": tok}, format="json"))

    request = factory.get("/api/shelves", HTTP_AUTHORIZATION=f"Bearer {tok}")
    response = api_shelves(request)

    assert response.status_code == 401
    assert response.data["code"] == "session_invalid"


@pytest.mark.django_db
def test_ac008_unknown_token_cannot_reach_a_protected_endpoint() -> None:
    request = factory.get("/api/shelves", HTTP_AUTHORIZATION="Bearer expired-token-0001")

    response = api_shelves(request)

    assert response.status_code == 401
    assert response.data["code"] == "session_invalid"


@pytest.mark.django_db
def test_ac008_missing_authorization_header_cannot_reach_a_protected_endpoint() -> None:
    request = factory.get("/api/shelves")

    response = api_shelves(request)

    assert response.status_code == 401
    assert response.data["code"] == "session_invalid"


@pytest.mark.django_db
def test_an_active_session_can_reach_a_protected_endpoint() -> None:
    tok = _signed_in_token()

    request = factory.get("/api/shelves", HTTP_AUTHORIZATION=f"Bearer {tok}")
    response = api_shelves(request)

    assert response.status_code == 200
