"""Integration tests for PATCH /api/books/{id} title/author edit (US-012)."""

import secrets

import pytest


@pytest.mark.django_db
def test_tc084_edit_a_books_title_and_author_with_valid_values(client):
    """TC-084: saving non-empty title and author for a book the user owns
    updates the book and the change is visible in the shelf's book list.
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
        {"name": "Classics"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    book_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Old Title", "author": "Old Author"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert book_response.status_code == 201
    book_id = book_response.json()["id"]

    patch_response = client.patch(
        f"/api/books/{book_id}",
        {"title": "Brave New World", "author": "Aldous Huxley"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert patch_response.status_code == 200
    assert patch_response.json()["title"] == "Brave New World"
    assert patch_response.json()["author"] == "Aldous Huxley"

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    books = books_response.json()
    assert any(b["title"] == "Brave New World" and b["author"] == "Aldous Huxley" for b in books)


@pytest.mark.django_db
def test_tc085_editing_a_book_not_owned_by_the_user_is_refused(client):
    """TC-085: a user cannot edit a book owned by another user; the edit is
    refused with 404 and the other user's book is unchanged.
    """
    carlos_pw = secrets.token_urlsafe(16)
    carlos_signup_response = client.post(
        "/api/auth/signup",
        {"email": "carlos@example.com", "password": carlos_pw},
        content_type="application/json",
    )
    assert carlos_signup_response.status_code == 201

    carlos_signin_response = client.post(
        "/api/auth/signin",
        {"email": "carlos@example.com", "password": carlos_pw},
        content_type="application/json",
    )
    assert carlos_signin_response.status_code == 200
    carlos_tok = carlos_signin_response.json()["token"]
    assert carlos_tok

    shelf_response = client.post(
        "/api/shelves",
        {"name": "Carlos Shelf"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {carlos_tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    book_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Original Title", "author": "Original Author"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {carlos_tok}",
    )
    assert book_response.status_code == 201
    book_id = book_response.json()["id"]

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

    patch_response = client.patch(
        f"/api/books/{book_id}",
        {"title": "Hacked Title", "author": "Hacked Author"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {maria_tok}",
    )
    assert patch_response.status_code == 404

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {carlos_tok}",
    )
    assert books_response.status_code == 200
    books = books_response.json()
    original = next(b for b in books if b["title"] == "Original Title")
    assert original["author"] == "Original Author"


@pytest.mark.django_db
def test_tc087_reject_edit_with_empty_title(client):
    """TC-087: saving an edit with an empty title is rejected and both
    fields are reported as required; the book stays unchanged.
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
        {"name": "Classics"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    book_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Dune", "author": "Frank Herbert"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert book_response.status_code == 201
    book_id = book_response.json()["id"]

    patch_response = client.patch(
        f"/api/books/{book_id}",
        {"title": "", "author": "Frank Herbert"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert patch_response.status_code == 400
    body = patch_response.json()
    assert "title" in body["message"].lower()
    assert "author" in body["message"].lower()
    assert "required" in body["message"].lower()

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    books = books_response.json()
    dune = next(b for b in books if b["title"] == "Dune")
    assert dune["author"] == "Frank Herbert"


@pytest.mark.django_db
def test_tc088_reject_edit_with_empty_author(client):
    """TC-088: saving an edit with an empty author is rejected and both
    fields are reported as required; the book stays unchanged.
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
        {"name": "Classics"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    book_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "1984", "author": "George Orwell"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert book_response.status_code == 201
    book_id = book_response.json()["id"]

    patch_response = client.patch(
        f"/api/books/{book_id}",
        {"title": "1984", "author": ""},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert patch_response.status_code == 400
    body = patch_response.json()
    assert "title" in body["message"].lower()
    assert "author" in body["message"].lower()
    assert "required" in body["message"].lower()

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    books = books_response.json()
    orwell_book = next(b for b in books if b["title"] == "1984")
    assert orwell_book["author"] == "George Orwell"
