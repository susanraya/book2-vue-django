"""Integration tests for POST /api/auth/signout (US-003)."""

import secrets

import pytest


@pytest.mark.django_db
def test_tc001_signout_ends_an_active_session(client):
    """TC-001: calling sign out revokes the session token on the server."""
    pw = secrets.token_urlsafe(16)

    client.post(
        "/api/auth/signup",
        {"email": "alice@example.com", "password": pw},
        content_type="application/json",
    )

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "alice@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    signout_response = client.post(
        "/api/auth/signout",
        {"token": tok},
        content_type="application/json",
    )

    assert signout_response.status_code == 200
    assert signout_response.json()["signed_out"] is True


@pytest.mark.django_db
def test_tc003_revoked_session_token_cannot_reach_protected_data(client):
    """TC-003: after sign out, the old session token is refused when used to
    call a protected endpoint.
    """
    pw = secrets.token_urlsafe(16)

    client.post(
        "/api/auth/signup",
        {"email": "alice@example.com", "password": pw},
        content_type="application/json",
    )

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "alice@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    signout_response = client.post(
        "/api/auth/signout",
        {"token": tok},
        content_type="application/json",
    )
    assert signout_response.status_code == 200
    assert signout_response.json()["signed_out"] is True

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )

    assert shelves_response.status_code == 401
    body = shelves_response.json()
    assert body["message"]


@pytest.mark.django_db
def test_tc005_expired_or_unknown_session_token_cannot_reach_protected_data(client):
    """TC-005: a session token that is not currently valid (expired or
    unrecognized) is refused when used to call a protected endpoint.
    """
    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION="Bearer expired-token-0001",
    )

    assert shelves_response.status_code == 401
    body = shelves_response.json()
    assert body["message"]
