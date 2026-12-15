"""Integration tests for PATCH /api/books/{id} read toggle (US-011)."""

import secrets

import pytest


@pytest.mark.django_db
def test_tc066_toggle_a_not_read_book_to_read(client):
    """TC-066: marking an owned not-read book as read changes its status
    and the change is retrievable.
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
        {"name": "Fiction"},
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
    assert book_response.json()["is_read"] is False

    patch_response = client.patch(
        f"/api/books/{book_id}",
        {"is_read": True},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert patch_response.status_code == 200
    assert patch_response.json()["is_read"] is True

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    dune = next(b for b in books_response.json() if b["title"] == "Dune")
    assert dune["is_read"] is True


@pytest.mark.django_db
def test_tc067_cannot_mark_another_users_book_as_read(client):
    """TC-067: trying to mark a book you don't own as read is refused and
    the book is unaffected.
    """
    alice_pw = secrets.token_urlsafe(16)
    alice_signup_response = client.post(
        "/api/auth/signup",
        {"email": "alice@example.com", "password": alice_pw},
        content_type="application/json",
    )
    assert alice_signup_response.status_code == 201

    alice_signin_response = client.post(
        "/api/auth/signin",
        {"email": "alice@example.com", "password": alice_pw},
        content_type="application/json",
    )
    assert alice_signin_response.status_code == 200
    alice_tok = alice_signin_response.json()["token"]
    assert alice_tok

    bob_pw = secrets.token_urlsafe(16)
    bob_signup_response = client.post(
        "/api/auth/signup",
        {"email": "bob@example.com", "password": bob_pw},
        content_type="application/json",
    )
    assert bob_signup_response.status_code == 201

    bob_signin_response = client.post(
        "/api/auth/signin",
        {"email": "bob@example.com", "password": bob_pw},
        content_type="application/json",
    )
    assert bob_signin_response.status_code == 200
    bob_tok = bob_signin_response.json()["token"]
    assert bob_tok

    shelf_response = client.post(
        "/api/shelves",
        {"name": "Sci-Fi"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    book_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Foundation", "author": "Isaac Asimov"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert book_response.status_code == 201
    book_id = book_response.json()["id"]
    assert book_response.json()["is_read"] is False

    patch_response = client.patch(
        f"/api/books/{book_id}",
        {"is_read": True},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert patch_response.status_code == 404

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert books_response.status_code == 200
    foundation = next(b for b in books_response.json() if b["title"] == "Foundation")
    assert foundation["is_read"] is False


@pytest.mark.django_db
def test_tc069_toggle_a_read_book_to_not_read(client):
    """TC-069: marking an owned read book as not-read changes its status
    and the change is retrievable.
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
        {"name": "Nonfiction"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    book_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Sapiens", "author": "Yuval Noah Harari"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert book_response.status_code == 201
    book_id = book_response.json()["id"]
    assert book_response.json()["is_read"] is False

    mark_read_response = client.patch(
        f"/api/books/{book_id}",
        {"is_read": True},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert mark_read_response.status_code == 200
    assert mark_read_response.json()["is_read"] is True

    mark_unread_response = client.patch(
        f"/api/books/{book_id}",
        {"is_read": False},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert mark_unread_response.status_code == 200
    assert mark_unread_response.json()["is_read"] is False

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    sapiens = next(b for b in books_response.json() if b["title"] == "Sapiens")
    assert sapiens["is_read"] is False


@pytest.mark.django_db
def test_tc070_cannot_mark_another_users_book_as_not_read(client):
    """TC-070: trying to mark a book you don't own as not-read is refused
    and the book is unaffected.
    """
    alice_pw = secrets.token_urlsafe(16)
    alice_signup_response = client.post(
        "/api/auth/signup",
        {"email": "alice@example.com", "password": alice_pw},
        content_type="application/json",
    )
    assert alice_signup_response.status_code == 201

    alice_signin_response = client.post(
        "/api/auth/signin",
        {"email": "alice@example.com", "password": alice_pw},
        content_type="application/json",
    )
    assert alice_signin_response.status_code == 200
    alice_tok = alice_signin_response.json()["token"]
    assert alice_tok

    bob_pw = secrets.token_urlsafe(16)
    bob_signup_response = client.post(
        "/api/auth/signup",
        {"email": "bob@example.com", "password": bob_pw},
        content_type="application/json",
    )
    assert bob_signup_response.status_code == 201

    bob_signin_response = client.post(
        "/api/auth/signin",
        {"email": "bob@example.com", "password": bob_pw},
        content_type="application/json",
    )
    assert bob_signin_response.status_code == 200
    bob_tok = bob_signin_response.json()["token"]
    assert bob_tok

    shelf_response = client.post(
        "/api/shelves",
        {"name": "Sci-Fi"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    book_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Foundation", "author": "Isaac Asimov"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert book_response.status_code == 201
    book_id = book_response.json()["id"]

    mark_read_response = client.patch(
        f"/api/books/{book_id}",
        {"is_read": True},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert mark_read_response.status_code == 200
    assert mark_read_response.json()["is_read"] is True

    patch_response = client.patch(
        f"/api/books/{book_id}",
        {"is_read": False},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert patch_response.status_code == 404

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert books_response.status_code == 200
    foundation = next(b for b in books_response.json() if b["title"] == "Foundation")
    assert foundation["is_read"] is True
