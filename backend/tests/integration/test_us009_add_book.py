"""Integration tests for POST /api/shelves/{id}/books (US-009)."""

import secrets

import pytest


@pytest.mark.django_db
def test_tc077_add_book_with_valid_title_and_author(client):
    """TC-077: a book is added to a shelf under its limit and defaults to
    not read.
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

    shelf_response = client.post(
        "/api/shelves",
        {"name": "Fantasy"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    add_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Dune", "author": "Frank Herbert"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert add_response.status_code == 201
    assert add_response.json()["is_read"] is False

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    books = books_response.json()
    dune = next(b for b in books if b["title"] == "Dune")
    assert dune["author"] == "Frank Herbert"
    assert dune["is_read"] is False


@pytest.mark.django_db
def test_tc079_reject_book_add_with_missing_title(client):
    """TC-079: a book with no title is rejected and not added."""
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "carol@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "carol@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    shelf_response = client.post(
        "/api/shelves",
        {"name": "Mystery"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    add_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "", "author": "Agatha Christie"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert add_response.status_code == 400
    body = add_response.json()
    assert "title" in body["message"].lower()
    assert "author" in body["message"].lower()
    assert "required" in body["message"].lower()

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    assert books_response.json() == []


@pytest.mark.django_db
def test_tc080_reject_book_add_with_missing_author(client):
    """TC-080: a book with no author is rejected and not added."""
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "carol2@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "carol2@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    shelf_response = client.post(
        "/api/shelves",
        {"name": "Mystery2"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    add_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Murder on the Links", "author": ""},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert add_response.status_code == 400
    body = add_response.json()
    assert "title" in body["message"].lower()
    assert "author" in body["message"].lower()
    assert "required" in body["message"].lower()

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    assert books_response.json() == []


@pytest.mark.django_db
def test_tc082_reject_book_add_when_shelf_is_at_the_book_limit(client):
    """TC-082: a shelf already holding MAX_BOOKS_PER_SHELF (50) books refuses
    one more book.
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

    shelf_response = client.post(
        "/api/shelves",
        {"name": "Classics"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    for i in range(1, 51):
        seed_response = client.post(
            f"/api/shelves/{shelf_id}/books",
            {"title": f"Book{i}", "author": f"Author{i}"},
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {tok}",
        )
        assert seed_response.status_code == 201

    add_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Book51", "author": "Author51"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert add_response.status_code == 409
    assert "full" in add_response.json()["message"].lower()

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    books = books_response.json()
    assert len(books) == 50
    assert not any(b["title"] == "Book51" for b in books)
