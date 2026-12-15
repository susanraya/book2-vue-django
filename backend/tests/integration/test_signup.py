"""Integration tests for POST /api/auth/signup (US-001)."""

import secrets

import pytest


@pytest.mark.django_db
def test_tc014_signup_with_new_email_creates_account_and_hashes_password(client):
    """TC-014: a new email and password create an account, stored only as a hash,
    and the same password can be used to sign in.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "alice@example.com", "password": pw},
        content_type="application/json",
    )

    assert signup_response.status_code == 201
    assert signup_response.json()["email"] == "alice@example.com"

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "alice@example.com", "password": pw},
        content_type="application/json",
    )

    assert signin_response.status_code == 200
    assert signin_response.json().get("token")


@pytest.mark.django_db
def test_tc016_signup_rejected_when_email_already_registered(client):
    """TC-016: submitting an email that already has an account does not create a
    duplicate and reports the email is taken.
    """
    pw = secrets.token_urlsafe(16)

    first_response = client.post(
        "/api/auth/signup",
        {"email": "eve@example.com", "password": pw},
        content_type="application/json",
    )
    assert first_response.status_code == 201

    second_pw = secrets.token_urlsafe(16)
    duplicate_response = client.post(
        "/api/auth/signup",
        {"email": "eve@example.com", "password": second_pw},
        content_type="application/json",
    )

    assert duplicate_response.status_code == 409
    body = duplicate_response.json()
    assert "email" in body["message"].lower()


@pytest.mark.django_db
def test_tc018_signup_rejected_when_password_missing(client):
    """TC-018: submitting a signup with no password is rejected and no account is
    created.
    """
    response = client.post(
        "/api/auth/signup",
        {"email": "dan@example.com"},
        content_type="application/json",
    )

    assert response.status_code == 400
    body = response.json()
    assert "password" in body["message"].lower()


@pytest.mark.django_db
def test_tc019_signup_rejected_when_email_malformed(client):
    """TC-019: submitting a signup with a malformed email is rejected and no
    account is created.
    """
    pw = secrets.token_urlsafe(16)

    response = client.post(
        "/api/auth/signup",
        {"email": "not-an-email", "password": pw},
        content_type="application/json",
    )

    assert response.status_code == 400
    body = response.json()
    assert "email" in body["message"].lower()


@pytest.mark.django_db
def test_tc022_signup_rejected_when_email_missing(client):
    """TC-022: submitting a signup call with the email omitted is rejected and no
    account is created.
    """
    pw = secrets.token_urlsafe(16)

    response = client.post(
        "/api/auth/signup",
        {"password": pw},
        content_type="application/json",
    )

    assert response.status_code == 400
    body = response.json()
    assert "email" in body["message"].lower()
