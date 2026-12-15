"""Unit tests for POST /api/auth/signin: correct credentials, wrong password, and
wrong/unknown email all returning the same generic invalid-credentials message.
"""

import secrets

import pytest
from django.contrib.auth.hashers import make_password
from rest_framework.test import APIRequestFactory

from app.api.api import api_auth_signin
from app.models import AuthToken, User

factory = APIRequestFactory()


@pytest.mark.django_db
def test_ac004_signs_in_with_correct_email_and_password() -> None:
    pw = secrets.token_urlsafe(16)
    User.objects.create(email="alice@example.com", password_hash=make_password(pw))
    request = factory.post(
        "/api/auth/signin", {"email": "alice@example.com", "password": pw}, format="json"
    )

    response = api_auth_signin(request)

    assert response.status_code == 200
    assert "token" in response.data
    assert response.data["token"]
    assert AuthToken.objects.filter(key=response.data["token"]).exists()


@pytest.mark.django_db
def test_ac005_rejects_a_wrong_password_with_generic_message() -> None:
    pw = secrets.token_urlsafe(16)
    wrong_pw = secrets.token_urlsafe(16)
    User.objects.create(email="carol@example.com", password_hash=make_password(pw))
    request = factory.post(
        "/api/auth/signin", {"email": "carol@example.com", "password": wrong_pw}, format="json"
    )

    response = api_auth_signin(request)

    assert response.status_code == 401
    assert response.data["code"] == "invalid_credentials"
    assert AuthToken.objects.count() == 0


@pytest.mark.django_db
def test_ac005_rejects_an_unregistered_email_with_the_same_generic_message() -> None:
    pw = secrets.token_urlsafe(16)
    request = factory.post(
        "/api/auth/signin", {"email": "ghost@example.com", "password": pw}, format="json"
    )

    response = api_auth_signin(request)

    assert response.status_code == 401
    assert response.data["code"] == "invalid_credentials"
    assert AuthToken.objects.count() == 0


@pytest.mark.django_db
def test_ac005_unregistered_email_and_wrong_password_give_identical_response() -> None:
    pw = secrets.token_urlsafe(16)
    wrong_pw = secrets.token_urlsafe(16)
    User.objects.create(email="dave@example.com", password_hash=make_password(pw))

    request_wrong_password = factory.post(
        "/api/auth/signin", {"email": "dave@example.com", "password": wrong_pw}, format="json"
    )
    request_unknown_email = factory.post(
        "/api/auth/signin", {"email": "nobody@example.com", "password": pw}, format="json"
    )

    response_wrong_password = api_auth_signin(request_wrong_password)
    response_unknown_email = api_auth_signin(request_unknown_email)

    assert response_wrong_password.status_code == response_unknown_email.status_code
    assert response_wrong_password.data == response_unknown_email.data


@pytest.mark.django_db
def test_ac005_rejects_a_missing_password_with_generic_message() -> None:
    request = factory.post("/api/auth/signin", {"email": "dan@example.com"}, format="json")

    response = api_auth_signin(request)

    assert response.status_code == 401
    assert response.data["code"] == "invalid_credentials"
