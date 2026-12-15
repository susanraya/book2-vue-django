"""Integration tests for GET /api/shelves/{id}/books (US-010)."""

import secrets

import pytest


@pytest.mark.django_db
def test_tc072_list_shelf_books_newest_first_with_details(client):
    """TC-072: the books endpoint returns a shelf's books ordered
    newest-added first, each with title, author and read status.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "maria@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "maria@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    shelf_response = client.post(
        "/api/shelves",
        {"name": "Sci-Fi"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    dune_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Dune", "author": "Frank Herbert", "is_read": True},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert dune_response.status_code == 201

    foundation_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Foundation", "author": "Isaac Asimov", "is_read": False},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert foundation_response.status_code == 201

    neuromancer_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Neuromancer", "author": "William Gibson", "is_read": False},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert neuromancer_response.status_code == 201

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    books = books_response.json()
    assert [b["title"] for b in books] == ["Neuromancer", "Foundation", "Dune"]

    neuromancer = books[0]
    assert neuromancer["author"] == "William Gibson"
    assert neuromancer["is_read"] is False

    foundation = books[1]
    assert foundation["author"] == "Isaac Asimov"
    assert foundation["is_read"] is False

    dune = books[2]
    assert dune["author"] == "Frank Herbert"
    assert dune["is_read"] is True


@pytest.mark.django_db
def test_tc074_listing_books_of_a_shelf_not_owned_by_the_caller_is_refused(client):
    """TC-074: requesting the books of a shelf owned by another user
    returns a 404 rather than exposing its contents.
    """
    maria_pw = secrets.token_urlsafe(16)
    maria_signup_response = client.post(
        "/api/auth/signup",
        {"email": "maria@example.com", "password": maria_pw},
        content_type="application/json",
    )
    assert maria_signup_response.status_code == 201

    maria_signin_response = client.post(
        "/api/auth/signin",
        {"email": "maria@example.com", "password": maria_pw},
        content_type="application/json",
    )
    assert maria_signin_response.status_code == 200
    maria_tok = maria_signin_response.json()["token"]
    assert maria_tok

    luis_pw = secrets.token_urlsafe(16)
    luis_signup_response = client.post(
        "/api/auth/signup",
        {"email": "luis@example.com", "password": luis_pw},
        content_type="application/json",
    )
    assert luis_signup_response.status_code == 201

    luis_signin_response = client.post(
        "/api/auth/signin",
        {"email": "luis@example.com", "password": luis_pw},
        content_type="application/json",
    )
    assert luis_signin_response.status_code == 200
    luis_tok = luis_signin_response.json()["token"]
    assert luis_tok

    mystery_response = client.post(
        "/api/shelves",
        {"name": "Mystery"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {luis_tok}",
    )
    assert mystery_response.status_code == 201
    mystery_id = mystery_response.json()["id"]

    books_response = client.get(
        f"/api/shelves/{mystery_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {maria_tok}",
    )
    assert books_response.status_code == 404


@pytest.mark.django_db
def test_tc075_listing_books_of_an_empty_shelf_returns_an_empty_list(client):
    """TC-075: the books endpoint returns an empty list for a shelf with
    no books.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "maria@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "maria@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    shelf_response = client.post(
        "/api/shelves",
        {"name": "Wishlist"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    assert books_response.json() == []
