"""Integration tests for ownership isolation across the shelf and book
endpoints (US-014).
"""

import secrets

import pytest


@pytest.mark.django_db
def test_tc107_listing_shelves_and_books_returns_only_the_signed_in_users_own_data(
    client,
):
    """TC-107: GET endpoints never include another user's shelves or books."""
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

    alice_shelf_response = client.post(
        "/api/shelves",
        {"name": "Fantasy Favorites"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert alice_shelf_response.status_code == 201
    alice_shelf_id = alice_shelf_response.json()["id"]

    alice_book_response = client.post(
        f"/api/shelves/{alice_shelf_id}/books",
        {"title": "Dune", "author": "Frank Herbert"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert alice_book_response.status_code == 201

    bob_shelf_response = client.post(
        "/api/shelves",
        {"name": "Sci-Fi Reads"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert bob_shelf_response.status_code == 201
    bob_shelf_id = bob_shelf_response.json()["id"]

    bob_book_response = client.post(
        f"/api/shelves/{bob_shelf_id}/books",
        {"title": "Foundation", "author": "Isaac Asimov"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert bob_book_response.status_code == 201

    alice_shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert alice_shelves_response.status_code == 200
    shelf_names = [s["name"] for s in alice_shelves_response.json()]
    assert "Fantasy Favorites" in shelf_names
    assert "Sci-Fi Reads" not in shelf_names

    alice_books_response = client.get(
        f"/api/shelves/{alice_shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert alice_books_response.status_code == 200
    books = alice_books_response.json()
    assert len(books) == 1
    assert books[0]["title"] == "Dune"
    assert books[0]["author"] == "Frank Herbert"
    assert not any(b["title"] == "Foundation" for b in books)


@pytest.mark.django_db
def test_tc109_requesting_another_users_shelf_by_id_returns_not_found(client):
    """TC-109: a request for another user's shelf reveals no detail."""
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

    bob_shelf_response = client.post(
        "/api/shelves",
        {"name": "Sci-Fi Reads"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert bob_shelf_response.status_code == 201
    bob_shelf_id = bob_shelf_response.json()["id"]

    bob_book_response = client.post(
        f"/api/shelves/{bob_shelf_id}/books",
        {"title": "Foundation", "author": "Isaac Asimov"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert bob_book_response.status_code == 201

    books_response = client.get(
        f"/api/shelves/{bob_shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert books_response.status_code == 404
    body = books_response.json()
    assert "Sci-Fi Reads" not in str(body)
    assert "Foundation" not in str(body)
    assert "Isaac Asimov" not in str(body)

    bob_books_response = client.get(
        f"/api/shelves/{bob_shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert bob_books_response.status_code == 200
    books = bob_books_response.json()
    assert len(books) == 1
    assert books[0]["title"] == "Foundation"
    assert books[0]["author"] == "Isaac Asimov"


@pytest.mark.django_db
def test_tc111_requesting_another_users_book_by_id_reveals_no_detail(client):
    """TC-111: requesting another user's book by its own id returns not
    found without revealing its title, author or read status.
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

    bob_shelf_response = client.post(
        "/api/shelves",
        {"name": "Sci-Fi Reads"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert bob_shelf_response.status_code == 201
    bob_shelf_id = bob_shelf_response.json()["id"]

    bob_book_response = client.post(
        f"/api/shelves/{bob_shelf_id}/books",
        {"title": "Foundation", "author": "Isaac Asimov"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert bob_book_response.status_code == 201
    bob_book_id = bob_book_response.json()["id"]

    patch_response = client.patch(
        f"/api/books/{bob_book_id}",
        {"is_read": True},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert patch_response.status_code == 404
    body = patch_response.json()
    assert "Foundation" not in str(body)
    assert "Isaac Asimov" not in str(body)

    bob_books_response = client.get(
        f"/api/shelves/{bob_shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert bob_books_response.status_code == 200
    books = bob_books_response.json()
    assert len(books) == 1
    assert books[0]["title"] == "Foundation"
    assert books[0]["author"] == "Isaac Asimov"
    assert books[0]["is_read"] is False


@pytest.mark.django_db
def test_tc112_renaming_or_deleting_another_users_shelf_is_refused(client):
    """TC-112: rename and delete on a not-owned shelf are refused as not
    found and leave the other user's shelf unchanged.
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

    bob_shelf_response = client.post(
        "/api/shelves",
        {"name": "Sci-Fi Reads"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert bob_shelf_response.status_code == 201
    bob_shelf_id = bob_shelf_response.json()["id"]

    rename_response = client.patch(
        f"/api/shelves/{bob_shelf_id}",
        {"name": "Hacked Shelf"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert rename_response.status_code == 404

    delete_response = client.delete(
        f"/api/shelves/{bob_shelf_id}",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert delete_response.status_code == 404

    bob_signin_again_response = client.post(
        "/api/auth/signin",
        {"email": "bob@example.com", "password": bob_pw},
        content_type="application/json",
    )
    assert bob_signin_again_response.status_code == 200
    bob_tok_again = bob_signin_again_response.json()["token"]
    assert bob_tok_again

    bob_shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok_again}",
    )
    assert bob_shelves_response.status_code == 200
    shelves = bob_shelves_response.json()
    assert any(s["name"] == "Sci-Fi Reads" for s in shelves)
    assert not any(s["name"] == "Hacked Shelf" for s in shelves)


@pytest.mark.django_db
def test_tc113_adding_editing_toggling_read_status_or_deleting_another_users_book_is_refused(
    client,
):
    """TC-113: write actions on a not-owned shelf or book are refused as
    not found and leave the other user's data unchanged.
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

    bob_shelf_response = client.post(
        "/api/shelves",
        {"name": "Sci-Fi Reads"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert bob_shelf_response.status_code == 201
    bob_shelf_id = bob_shelf_response.json()["id"]

    bob_book_response = client.post(
        f"/api/shelves/{bob_shelf_id}/books",
        {"title": "Foundation", "author": "Isaac Asimov"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert bob_book_response.status_code == 201
    bob_book_id = bob_book_response.json()["id"]

    add_response = client.post(
        f"/api/shelves/{bob_shelf_id}/books",
        {"title": "Intruder Book", "author": "Nobody"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert add_response.status_code == 404

    edit_response = client.patch(
        f"/api/books/{bob_book_id}",
        {"title": "Changed Title", "author": "Changed Author"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert edit_response.status_code == 404

    toggle_response = client.patch(
        f"/api/books/{bob_book_id}",
        {"is_read": True},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert toggle_response.status_code == 404

    delete_response = client.delete(
        f"/api/books/{bob_book_id}",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert delete_response.status_code == 404

    bob_signin_again_response = client.post(
        "/api/auth/signin",
        {"email": "bob@example.com", "password": bob_pw},
        content_type="application/json",
    )
    assert bob_signin_again_response.status_code == 200
    bob_tok_again = bob_signin_again_response.json()["token"]
    assert bob_tok_again

    bob_books_response = client.get(
        f"/api/shelves/{bob_shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok_again}",
    )
    assert bob_books_response.status_code == 200
    books = bob_books_response.json()
    assert len(books) == 1
    assert books[0]["title"] == "Foundation"
    assert books[0]["author"] == "Isaac Asimov"
    assert books[0]["is_read"] is False
