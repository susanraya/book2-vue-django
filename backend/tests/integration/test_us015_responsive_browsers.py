"""Integration tests for device-agnostic API behavior (US-015)."""

import secrets

import pytest

DESKTOP_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/125.0 Safari/537.36 (desktop)"
)
MOBILE_USER_AGENT = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit Mobile Safari"
)


@pytest.mark.django_db
def test_tc103_all_shelf_and_book_actions_succeed_for_a_desktop_client(client):
    """TC-103: every shelf and book action succeeds when invoked as a desktop
    browser client would invoke it, with no action blocked or altered because
    of device type.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "luna.desktop@example.com", "password": pw},
        content_type="application/json",
        HTTP_USER_AGENT=DESKTOP_USER_AGENT,
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "luna.desktop@example.com", "password": pw},
        content_type="application/json",
        HTTP_USER_AGENT=DESKTOP_USER_AGENT,
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    shelf_response = client.post(
        "/api/shelves",
        {"name": "Sci-Fi"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
        HTTP_USER_AGENT=DESKTOP_USER_AGENT,
    )
    assert shelf_response.status_code == 201
    assert shelf_response.json()["name"] == "Sci-Fi"
    shelf_id = shelf_response.json()["id"]

    book_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Dune", "author": "Frank Herbert"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
        HTTP_USER_AGENT=DESKTOP_USER_AGENT,
    )
    assert book_response.status_code == 201
    assert book_response.json()["is_read"] is False
    book_id = book_response.json()["id"]

    toggle_response = client.patch(
        f"/api/books/{book_id}",
        {"is_read": True},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
        HTTP_USER_AGENT=DESKTOP_USER_AGENT,
    )
    assert toggle_response.status_code == 200
    assert toggle_response.json()["is_read"] is True

    edit_response = client.patch(
        f"/api/books/{book_id}",
        {"title": "Dune Messiah", "author": "Frank Herbert"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
        HTTP_USER_AGENT=DESKTOP_USER_AGENT,
    )
    assert edit_response.status_code == 200
    assert edit_response.json()["title"] == "Dune Messiah"

    delete_book_response = client.delete(
        f"/api/books/{book_id}",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
        HTTP_USER_AGENT=DESKTOP_USER_AGENT,
    )
    assert delete_book_response.status_code == 204

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
        HTTP_USER_AGENT=DESKTOP_USER_AGENT,
    )
    assert books_response.status_code == 200
    assert not any(b["title"] == "Dune Messiah" for b in books_response.json())

    delete_shelf_response = client.delete(
        f"/api/shelves/{shelf_id}",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
        HTTP_USER_AGENT=DESKTOP_USER_AGENT,
    )
    assert delete_shelf_response.status_code == 204

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
        HTTP_USER_AGENT=DESKTOP_USER_AGENT,
    )
    assert shelves_response.status_code == 200
    assert not any(s["name"] == "Sci-Fi" for s in shelves_response.json())


@pytest.mark.django_db
def test_tc105_the_api_treats_a_mobile_browser_client_identically_to_a_desktop_client(
    client,
):
    """TC-105: no backend endpoint special-cases a mobile User-Agent; the
    same shelf and book actions that succeed for a desktop client also
    succeed, with the same outcomes, when invoked as a mobile browser would
    invoke them.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "mo.mobile@example.com", "password": pw},
        content_type="application/json",
        HTTP_USER_AGENT=MOBILE_USER_AGENT,
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "mo.mobile@example.com", "password": pw},
        content_type="application/json",
        HTTP_USER_AGENT=MOBILE_USER_AGENT,
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    shelf_response = client.post(
        "/api/shelves",
        {"name": "Mystery"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
        HTTP_USER_AGENT=MOBILE_USER_AGENT,
    )
    assert shelf_response.status_code == 201
    assert shelf_response.json()["name"] == "Mystery"
    shelf_id = shelf_response.json()["id"]

    book_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Gone Girl", "author": "Gillian Flynn"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
        HTTP_USER_AGENT=MOBILE_USER_AGENT,
    )
    assert book_response.status_code == 201
    assert book_response.json()["is_read"] is False
    book_id = book_response.json()["id"]

    toggle_response = client.patch(
        f"/api/books/{book_id}",
        {"is_read": True},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
        HTTP_USER_AGENT=MOBILE_USER_AGENT,
    )
    assert toggle_response.status_code == 200
    assert toggle_response.json()["is_read"] is True

    edit_response = client.patch(
        f"/api/books/{book_id}",
        {"title": "Gone Girl (Special Edition)", "author": "Gillian Flynn"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
        HTTP_USER_AGENT=MOBILE_USER_AGENT,
    )
    assert edit_response.status_code == 200
    assert edit_response.json()["title"] == "Gone Girl (Special Edition)"

    delete_book_response = client.delete(
        f"/api/books/{book_id}",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
        HTTP_USER_AGENT=MOBILE_USER_AGENT,
    )
    assert delete_book_response.status_code == 204

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
        HTTP_USER_AGENT=MOBILE_USER_AGENT,
    )
    assert books_response.status_code == 200
    assert not any(b["title"] == "Gone Girl (Special Edition)" for b in books_response.json())

    delete_shelf_response = client.delete(
        f"/api/shelves/{shelf_id}",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
        HTTP_USER_AGENT=MOBILE_USER_AGENT,
    )
    assert delete_shelf_response.status_code == 204

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
        HTTP_USER_AGENT=MOBILE_USER_AGENT,
    )
    assert shelves_response.status_code == 200
    assert not any(s["name"] == "Mystery" for s in shelves_response.json())
