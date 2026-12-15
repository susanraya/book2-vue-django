"""Integration tests for POST /api/auth/signin (US-002)."""

import secrets

import pytest


@pytest.mark.django_db
def test_tc006_signin_succeeds_with_correct_email_and_password(client):
    """TC-006: a registered user can authenticate and receive a session token."""
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "alice@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "alice@example.com", "password": pw},
        content_type="application/json",
    )

    assert signin_response.status_code == 200
    assert signin_response.json().get("token")


@pytest.mark.django_db
def test_tc008_signin_fails_with_generic_message_for_wrong_password(client):
    """TC-008: a correct email with a wrong password gives a single generic
    invalid-credentials response, with no indication that the email itself is
    correct or registered.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "carol@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    wrong_pw = secrets.token_urlsafe(16)
    signin_response = client.post(
        "/api/auth/signin",
        {"email": "carol@example.com", "password": wrong_pw},
        content_type="application/json",
    )

    assert signin_response.status_code == 401
    body = signin_response.json()
    assert body["message"]
    assert "carol" not in body["message"].lower()
    assert "exist" not in body["message"].lower()


@pytest.mark.django_db
def test_tc009_signin_fails_with_same_generic_message_for_unregistered_email(client):
    """TC-009: an unregistered email returns the identical generic message and
    status as a wrong password, so existence of the email is never revealed.
    """
    pw = secrets.token_urlsafe(16)
    client.post(
        "/api/auth/signup",
        {"email": "carol2@example.com", "password": pw},
        content_type="application/json",
    )
    wrong_pw = secrets.token_urlsafe(16)
    wrong_password_response = client.post(
        "/api/auth/signin",
        {"email": "carol2@example.com", "password": wrong_pw},
        content_type="application/json",
    )

    other_pw = secrets.token_urlsafe(16)
    unregistered_response = client.post(
        "/api/auth/signin",
        {"email": "ghost@example.com", "password": other_pw},
        content_type="application/json",
    )

    assert unregistered_response.status_code == wrong_password_response.status_code
    assert unregistered_response.status_code == 401
    assert unregistered_response.json()["message"] == wrong_password_response.json()["message"]
    assert "ghost" not in unregistered_response.json()["message"].lower()


@pytest.mark.django_db
def test_tc012_new_account_has_full_access_immediately_with_no_verification_gate(
    client,
):
    """TC-012: a new account can sign in and use the API right after signup, with
    no email-verification gate of any kind.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "erin@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "erin@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )

    assert shelves_response.status_code == 200
    assert shelves_response.json() == []
