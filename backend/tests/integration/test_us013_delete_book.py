"""Integration tests for DELETE /api/books/{id} (US-013)."""

import secrets

import pytest


@pytest.mark.django_db
def test_tc097_book_remains_retrievable_without_an_explicit_delete_call(client):
    """TC-097: a book is only removed by an explicit DELETE call, never by
    merely listing or viewing it.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "dana@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "dana@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    shelf_response = client.post(
        "/api/shelves",
        {"name": "To Read"},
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

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    books = books_response.json()
    assert any(b["title"] == "The Hobbit" and b["author"] == "J.R.R. Tolkien" for b in books)


@pytest.mark.django_db
def test_tc099_deleting_a_book_permanently_removes_it(client):
    """TC-099: calling the delete endpoint permanently removes the book
    from its shelf.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "dana@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "dana@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    shelf_response = client.post(
        "/api/shelves",
        {"name": "To Read"},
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

    delete_response = client.delete(
        f"/api/books/{book_id}",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert delete_response.status_code == 200

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    books = books_response.json()
    assert not any(b["title"] == "1984" for b in books)


@pytest.mark.django_db
def test_tc100_deleting_a_book_not_owned_by_the_caller_is_refused(client):
    """TC-100: a user cannot permanently remove a book they do not own;
    the deletion is refused with 404 and the book remains unchanged.
    """
    eve_pw = secrets.token_urlsafe(16)
    eve_signup_response = client.post(
        "/api/auth/signup",
        {"email": "eve@example.com", "password": eve_pw},
        content_type="application/json",
    )
    assert eve_signup_response.status_code == 201

    eve_signin_response = client.post(
        "/api/auth/signin",
        {"email": "eve@example.com", "password": eve_pw},
        content_type="application/json",
    )
    assert eve_signin_response.status_code == 200
    eve_tok = eve_signin_response.json()["token"]
    assert eve_tok

    shelf_response = client.post(
        "/api/shelves",
        {"name": "Classics"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {eve_tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    book_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Dune", "author": "Frank Herbert"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {eve_tok}",
    )
    assert book_response.status_code == 201
    book_id = book_response.json()["id"]

    dana_pw = secrets.token_urlsafe(16)
    dana_signup_response = client.post(
        "/api/auth/signup",
        {"email": "dana@example.com", "password": dana_pw},
        content_type="application/json",
    )
    assert dana_signup_response.status_code == 201

    dana_signin_response = client.post(
        "/api/auth/signin",
        {"email": "dana@example.com", "password": dana_pw},
        content_type="application/json",
    )
    assert dana_signin_response.status_code == 200
    dana_tok = dana_signin_response.json()["token"]
    assert dana_tok

    delete_response = client.delete(
        f"/api/books/{book_id}",
        HTTP_AUTHORIZATION=f"Bearer {dana_tok}",
    )
    assert delete_response.status_code == 404

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {eve_tok}",
    )
    assert books_response.status_code == 200
    books = books_response.json()
    dune = next(b for b in books if b["title"] == "Dune")
    assert dune["author"] == "Frank Herbert"


@pytest.mark.django_db
def test_tc102_book_remains_fully_intact_and_editable_after_a_cancelled_deletion(
    client,
):
    """TC-102: when deletion is not confirmed (no DELETE call made), the
    book is not only present but remains fully usable.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "dana@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "dana@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    shelf_response = client.post(
        "/api/shelves",
        {"name": "To Read"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    book_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "To Kill a Mockingbird", "author": "Harper Lee"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert book_response.status_code == 201
    book_id = book_response.json()["id"]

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
    books = books_response.json()
    mockingbird = next(b for b in books if b["title"] == "To Kill a Mockingbird")
    assert mockingbird["author"] == "Harper Lee"
    assert mockingbird["is_read"] is True
