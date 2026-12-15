"""Unit tests for POST /api/auth/signup: validation, hashing, and duplicate email."""

import secrets

import pytest
from django.contrib.auth.hashers import check_password, make_password
from rest_framework.test import APIRequestFactory

from app.api.api import api_auth_signup
from app.models import User
from app.serializers import SignupRequest

factory = APIRequestFactory()


@pytest.mark.django_db
def test_ac001_creates_account_and_stores_password_only_as_a_hash() -> None:
    pw = secrets.token_urlsafe(16)
    request = factory.post(
        "/api/auth/signup", {"email": "alice@example.com", "password": pw}, format="json"
    )

    response = api_auth_signup(request)

    assert response.status_code == 201
    assert response.data["email"] == "alice@example.com"
    user = User.objects.get(email="alice@example.com")
    assert user.password_hash != pw
    assert check_password(pw, user.password_hash)


@pytest.mark.django_db
def test_ac002_rejects_an_email_already_registered() -> None:
    existing_pw = secrets.token_urlsafe(16)
    User.objects.create(email="eve@example.com", password_hash=make_password(existing_pw))
    new_pw = secrets.token_urlsafe(16)
    request = factory.post(
        "/api/auth/signup", {"email": "eve@example.com", "password": new_pw}, format="json"
    )

    response = api_auth_signup(request)

    assert response.status_code == 409
    assert response.data["code"] == "email_already_registered"
    assert User.objects.filter(email="eve@example.com").count() == 1


@pytest.mark.django_db
def test_ac003_rejects_a_missing_password() -> None:
    request = factory.post("/api/auth/signup", {"email": "dan@example.com"}, format="json")

    response = api_auth_signup(request)

    assert response.status_code == 400
    assert response.data["code"] == "password_required"
    assert not User.objects.filter(email="dan@example.com").exists()


@pytest.mark.django_db
def test_ac003_rejects_a_blank_password() -> None:
    request = factory.post(
        "/api/auth/signup", {"email": "dan@example.com", "password": ""}, format="json"
    )

    response = api_auth_signup(request)

    assert response.status_code == 400
    assert response.data["code"] == "password_required"


@pytest.mark.django_db
def test_ac003_rejects_a_malformed_email() -> None:
    pw = secrets.token_urlsafe(16)
    request = factory.post(
        "/api/auth/signup", {"email": "not-an-email", "password": pw}, format="json"
    )

    response = api_auth_signup(request)

    assert response.status_code == 400
    assert response.data["code"] == "email_invalid"
    assert not User.objects.filter(email="not-an-email").exists()


@pytest.mark.django_db
def test_ac003_rejects_a_missing_email() -> None:
    pw = secrets.token_urlsafe(16)
    request = factory.post("/api/auth/signup", {"password": pw}, format="json")

    response = api_auth_signup(request)

    assert response.status_code == 400
    assert response.data["code"] == "email_required"


def test_signup_request_serializer_rejects_a_blank_password() -> None:
    serializer = SignupRequest(data={"email": "x@example.com", "password": ""})

    assert not serializer.is_valid()
    assert "password" in serializer.errors


def test_signup_request_serializer_rejects_a_malformed_email() -> None:
    serializer = SignupRequest(data={"email": "not-an-email", "password": "GoodPass!1"})

    assert not serializer.is_valid()
    assert "email" in serializer.errors
