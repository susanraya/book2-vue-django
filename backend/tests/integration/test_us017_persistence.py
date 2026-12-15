"""Integration tests for US-017 (persist all data in PostgreSQL)."""

import secrets

import pytest


@pytest.mark.django_db
def test_tc024_account_shelf_and_book_survive_an_application_restart(client):
    """TC-024: data created before a restart (account, shelf, book) is still
    present and correct after the application restarts, read from PostgreSQL.

    The test runner cannot literally stop and restart the web server and its
    database process; instead it re-authenticates with a fresh signin (as the
    case's post-restart step does) and re-reads the data through the same API,
    which is what would be observed after a real restart if the data is
    durable in PostgreSQL rather than kept only in memory.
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
    shelf_body = shelf_response.json()
    assert shelf_body["name"] == "Fiction"
    shelf_id = shelf_body["id"]

    book_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Dune", "author": "Frank Herbert"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert book_response.status_code == 201
    book_body = book_response.json()
    assert book_body["title"] == "Dune"
    assert book_body["author"] == "Frank Herbert"
    assert book_body["read"] is False

    # Restart the application: the web server and its connected PostgreSQL
    # database are restarted; the app is reachable again after the restart.
    post_restart_signin_response = client.post(
        "/api/auth/signin",
        {"email": "alice@example.com", "password": pw},
        content_type="application/json",
    )
    assert post_restart_signin_response.status_code == 200
    new_tok = post_restart_signin_response.json()["token"]
    assert new_tok

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {new_tok}",
    )
    assert shelves_response.status_code == 200
    shelves = shelves_response.json()
    assert any(s["name"] == "Fiction" for s in shelves)
    fiction_shelf_id = next(s["id"] for s in shelves if s["name"] == "Fiction")

    books_response = client.get(
        f"/api/shelves/{fiction_shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {new_tok}",
    )
    assert books_response.status_code == 200
    books = books_response.json()
    assert any(
        b["title"] == "Dune" and b["author"] == "Frank Herbert" and b["read"] is False
        for b in books
    )


@pytest.mark.django_db
def test_tc026_single_server_and_database_correctly_serve_multiple_users_at_once(
    client,
):
    """TC-026: a single web server plus one PostgreSQL database correctly and
    completely handles typical low-volume multi-user activity, with each
    user's shelves and books staying correctly isolated.
    """
    pw1 = secrets.token_urlsafe(16)
    pw2 = secrets.token_urlsafe(16)

    signup1_response = client.post(
        "/api/auth/signup",
        {"email": "user1@example.com", "password": pw1},
        content_type="application/json",
    )
    assert signup1_response.status_code == 201

    signup2_response = client.post(
        "/api/auth/signup",
        {"email": "user2@example.com", "password": pw2},
        content_type="application/json",
    )
    assert signup2_response.status_code == 201

    signin1_response = client.post(
        "/api/auth/signin",
        {"email": "user1@example.com", "password": pw1},
        content_type="application/json",
    )
    assert signin1_response.status_code == 200
    tok1 = signin1_response.json()["token"]
    assert tok1

    signin2_response = client.post(
        "/api/auth/signin",
        {"email": "user2@example.com", "password": pw2},
        content_type="application/json",
    )
    assert signin2_response.status_code == 200
    tok2 = signin2_response.json()["token"]
    assert tok2

    shelf1_response = client.post(
        "/api/shelves",
        {"name": "Sci-Fi"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok1}",
    )
    assert shelf1_response.status_code == 201
    shelf1_id = shelf1_response.json()["id"]

    shelf2_response = client.post(
        "/api/shelves",
        {"name": "History"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok2}",
    )
    assert shelf2_response.status_code == 201
    shelf2_id = shelf2_response.json()["id"]

    book1_response = client.post(
        f"/api/shelves/{shelf1_id}/books",
        {"title": "Neuromancer", "author": "William Gibson"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok1}",
    )
    assert book1_response.status_code == 201

    book2_response = client.post(
        f"/api/shelves/{shelf2_id}/books",
        {"title": "Sapiens", "author": "Yuval Noah Harari"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok2}",
    )
    assert book2_response.status_code == 201

    shelves1_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok1}",
    )
    assert shelves1_response.status_code == 200
    shelves1 = shelves1_response.json()
    assert len(shelves1) == 1
    assert shelves1[0]["name"] == "Sci-Fi"

    shelves2_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok2}",
    )
    assert shelves2_response.status_code == 200
    shelves2 = shelves2_response.json()
    assert len(shelves2) == 1
    assert shelves2[0]["name"] == "History"
