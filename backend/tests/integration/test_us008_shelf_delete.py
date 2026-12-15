"""Integration tests for DELETE /api/shelves/{id} (US-008)."""

import secrets

import pytest


@pytest.mark.django_db
def test_tc059_shelf_and_books_remain_untouched_before_any_confirmation_step(client):
    """TC-059: nothing is removed merely by data existing before a delete is
    confirmed.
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
        {"name": "Sci-Fi Favorites"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    dune_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Dune", "author": "Frank Herbert", "is_read": False},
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

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelves_response.status_code == 200
    shelf_names = [s["name"] for s in shelves_response.json()]
    assert "Sci-Fi Favorites" in shelf_names

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    book_titles = [b["title"] for b in books_response.json()]
    assert "Dune" in book_titles
    assert "Foundation" in book_titles


@pytest.mark.django_db
def test_tc061_confirmed_deletion_permanently_removes_shelf_and_its_books(client):
    """TC-061: deleting a shelf removes it and its books with no trace left."""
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
        {"name": "Sci-Fi Favorites"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    dune_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Dune", "author": "Frank Herbert", "is_read": False},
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

    delete_response = client.delete(
        f"/api/shelves/{shelf_id}",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert delete_response.status_code in (200, 204)

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelves_response.status_code == 200
    shelf_names = [s["name"] for s in shelves_response.json()]
    assert "Sci-Fi Favorites" not in shelf_names

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 404


@pytest.mark.django_db
def test_tc063_deleting_a_shelf_you_do_not_own_fails(client):
    """TC-063: deleting another user's shelf is refused and the shelf
    remains intact.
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

    shelf_response = client.post(
        "/api/shelves",
        {"name": "Sci-Fi Favorites"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    dune_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Dune", "author": "Frank Herbert", "is_read": False},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert dune_response.status_code == 201

    foundation_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Foundation", "author": "Isaac Asimov", "is_read": False},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert foundation_response.status_code == 201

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

    delete_response = client.delete(
        f"/api/shelves/{shelf_id}",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert delete_response.status_code == 404

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert books_response.status_code == 200
    book_titles = [b["title"] for b in books_response.json()]
    assert "Dune" in book_titles
    assert "Foundation" in book_titles


@pytest.mark.django_db
def test_tc064_shelf_and_books_remain_after_a_cancelled_deletion(client):
    """TC-064: when no delete request is sent (as happens on cancel), a
    different shelf and its books stay unchanged.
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
        {"name": "Mystery Picks"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    hound_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {
            "title": "The Hound of the Baskervilles",
            "author": "Arthur Conan Doyle",
            "is_read": False,
        },
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert hound_response.status_code == 201

    gone_girl_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Gone Girl", "author": "Gillian Flynn", "is_read": False},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert gone_girl_response.status_code == 201

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelves_response.status_code == 200
    shelf_names = [s["name"] for s in shelves_response.json()]
    assert "Mystery Picks" in shelf_names

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    book_titles = [b["title"] for b in books_response.json()]
    assert "The Hound of the Baskervilles" in book_titles
    assert "Gone Girl" in book_titles
