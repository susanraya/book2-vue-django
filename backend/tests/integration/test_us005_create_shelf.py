"""Integration tests for POST /api/shelves (US-005)."""

import secrets

import pytest


@pytest.mark.django_db
def test_tc051_create_a_shelf_with_a_valid_unique_name(client):
    """TC-051: a signed-in user can create a shelf with a 1-100 character
    unique name and see it listed.
    """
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
    tok = signin_response.json()["token"]
    assert tok

    create_response = client.post(
        "/api/shelves",
        {"name": "Fantasy"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert create_response.status_code == 201

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelves_response.status_code == 200
    assert any(s["name"] == "Fantasy" for s in shelves_response.json())


@pytest.mark.django_db
def test_tc053_creating_a_shelf_with_a_name_already_used_is_rejected(client):
    """TC-053: a duplicate shelf name for the same user is rejected with a
    name-taken message, and no new shelf is created.
    """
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
    tok = signin_response.json()["token"]
    assert tok

    first_response = client.post(
        "/api/shelves",
        {"name": "Mystery"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert first_response.status_code == 201

    second_response = client.post(
        "/api/shelves",
        {"name": "Mystery"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert second_response.status_code == 409
    assert second_response.json()["message"] == "name is taken"

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelves_response.status_code == 200
    mystery_shelves = [s for s in shelves_response.json() if s["name"] == "Mystery"]
    assert len(mystery_shelves) == 1


@pytest.mark.django_db
def test_tc055_creating_a_shelf_with_an_empty_name_is_rejected(client):
    """TC-055: submitting an empty shelf name is rejected and no shelf is
    created.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "bob@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "bob@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    create_response = client.post(
        "/api/shelves",
        {"name": ""},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert create_response.status_code == 400
    assert "required" in create_response.json()["message"].lower()

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelves_response.status_code == 200
    assert shelves_response.json() == []


@pytest.mark.django_db
def test_tc056_creating_a_shelf_with_a_name_over_100_characters_is_rejected(client):
    """TC-056: submitting a shelf name longer than 100 characters is rejected
    and no shelf is created.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "bob@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "bob@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    too_long_name = "A" * 101
    create_response = client.post(
        "/api/shelves",
        {"name": too_long_name},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert create_response.status_code == 400
    assert "100" in create_response.json()["message"]

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelves_response.status_code == 200
    assert shelves_response.json() == []
