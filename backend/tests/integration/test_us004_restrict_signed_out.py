"""Integration tests for US-004 (restrict signed-out visitors to sign-in)."""

import secrets

import pytest


@pytest.mark.django_db
def test_tc028_listing_shelves_without_a_session_is_refused(client):
    """TC-028: an unauthenticated caller cannot retrieve any shelf data."""
    response = client.get("/api/shelves")

    assert response.status_code == 401
    body = response.json()
    assert "shelves" not in body
    assert not isinstance(body, list)


@pytest.mark.django_db
def test_tc029_listing_a_shelfs_books_without_a_session_is_refused_even_when_the_shelf_exists(
    client,
):
    """TC-029: an unauthenticated caller cannot retrieve book data for an
    existing shelf, even when that shelf (owned by another, signed-in user)
    genuinely exists.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "mia@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "mia@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    shelf_response = client.post(
        "/api/shelves",
        {"name": "Fantasy"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    book_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "The Hobbit", "author": "J.R.R. Tolkien"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert book_response.status_code == 201

    books_response = client.get(f"/api/shelves/{shelf_id}/books")

    assert books_response.status_code == 401
    body = books_response.json()
    assert not isinstance(body, list)
    assert "books" not in body


@pytest.mark.django_db
def test_tc030_creating_a_shelf_without_a_session_is_refused(client):
    """TC-030: an unauthenticated caller cannot create data."""
    response = client.post(
        "/api/shelves",
        {"name": "My Shelf"},
        content_type="application/json",
    )

    assert response.status_code == 401

    signup_pw = secrets.token_urlsafe(16)
    client.post(
        "/api/auth/signup",
        {"email": "check-no-shelf@example.com", "password": signup_pw},
        content_type="application/json",
    )
    signin_response = client.post(
        "/api/auth/signin",
        {"email": "check-no-shelf@example.com", "password": signup_pw},
        content_type="application/json",
    )
    tok = signin_response.json()["token"]

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelves_response.status_code == 200
    assert not any(s["name"] == "My Shelf" for s in shelves_response.json())
