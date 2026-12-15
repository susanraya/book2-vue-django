"""Integration tests for GET /api/shelves (US-006)."""

import secrets

import pytest


@pytest.mark.django_db
def test_tc033_list_shelves_and_view_one_shelfs_books(client):
    """TC-033: a signed-in user with shelves can list them and fetch a
    chosen shelf's books, each with its author and read status.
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

    fantasy_response = client.post(
        "/api/shelves",
        {"name": "Fantasy"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert fantasy_response.status_code == 201
    fantasy_id = fantasy_response.json()["id"]

    scifi_response = client.post(
        "/api/shelves",
        {"name": "Sci-Fi"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert scifi_response.status_code == 201

    dune_response = client.post(
        f"/api/shelves/{fantasy_id}/books",
        {"title": "Dune", "author": "Frank Herbert", "is_read": False},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert dune_response.status_code == 201

    neuromancer_response = client.post(
        f"/api/shelves/{fantasy_id}/books",
        {"title": "Neuromancer", "author": "William Gibson", "is_read": True},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert neuromancer_response.status_code == 201

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelves_response.status_code == 200
    shelf_names = [s["name"] for s in shelves_response.json()]
    assert "Fantasy" in shelf_names
    assert "Sci-Fi" in shelf_names

    books_response = client.get(
        f"/api/shelves/{fantasy_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    books = books_response.json()
    assert len(books) == 2

    dune = next(b for b in books if b["title"] == "Dune")
    assert dune["author"] == "Frank Herbert"
    assert dune["is_read"] is False

    neuromancer = next(b for b in books if b["title"] == "Neuromancer")
    assert neuromancer["author"] == "William Gibson"
    assert neuromancer["is_read"] is True


@pytest.mark.django_db
def test_tc034_cannot_view_books_of_a_shelf_owned_by_another_user(client):
    """TC-034: a user cannot open another user's shelf to view its books;
    the request is refused with a not-found response.
    """
    mia_pw = secrets.token_urlsafe(16)
    mia_signup_response = client.post(
        "/api/auth/signup",
        {"email": "mia@example.com", "password": mia_pw},
        content_type="application/json",
    )
    assert mia_signup_response.status_code == 201

    mia_signin_response = client.post(
        "/api/auth/signin",
        {"email": "mia@example.com", "password": mia_pw},
        content_type="application/json",
    )
    assert mia_signin_response.status_code == 200
    mia_tok = mia_signin_response.json()["token"]
    assert mia_tok

    liam_pw = secrets.token_urlsafe(16)
    liam_signup_response = client.post(
        "/api/auth/signup",
        {"email": "liam@example.com", "password": liam_pw},
        content_type="application/json",
    )
    assert liam_signup_response.status_code == 201

    liam_signin_response = client.post(
        "/api/auth/signin",
        {"email": "liam@example.com", "password": liam_pw},
        content_type="application/json",
    )
    assert liam_signin_response.status_code == 200
    liam_tok = liam_signin_response.json()["token"]
    assert liam_tok

    comics_response = client.post(
        "/api/shelves",
        {"name": "Comics"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {liam_tok}",
    )
    assert comics_response.status_code == 201
    comics_id = comics_response.json()["id"]

    books_response = client.get(
        f"/api/shelves/{comics_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {mia_tok}",
    )
    assert books_response.status_code == 404


@pytest.mark.django_db
def test_tc036_new_users_shelf_list_is_empty(client):
    """TC-036: a signed-in user with no shelves gets an empty list from the
    shelves endpoint.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "noah@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "noah@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelves_response.status_code == 200
    assert shelves_response.json() == []
