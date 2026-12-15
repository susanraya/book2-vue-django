"""Integration tests for the app-wide MAX_BOOKS_PER_SHELF setting (US-016)."""

import secrets

import pytest
from django.test import override_settings


@pytest.mark.django_db
def test_tc090_default_limit_of_50_books_per_shelf_is_enforced(client):
    """TC-090: with no override, a shelf accepts its 50th book and rejects
    its 51st.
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
        {"name": "Classics"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    for i in range(1, 50):
        seed_response = client.post(
            f"/api/shelves/{shelf_id}/books",
            {"title": f"Book-{i:02d}", "author": "Author A"},
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {tok}",
        )
        assert seed_response.status_code == 201

    book_50_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Book-50", "author": "Author A"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert book_50_response.status_code == 201

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    assert len(books_response.json()) == 50

    book_51_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Book-51", "author": "Author A"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert book_51_response.status_code == 409
    assert "shelf is full" in book_51_response.json()["message"].lower()

    final_books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert final_books_response.status_code == 200
    final_books = final_books_response.json()
    assert len(final_books) == 50
    assert not any(b["title"] == "Book-51" for b in final_books)


@pytest.mark.django_db
def test_tc091_default_limit_of_50_applies_the_same_way_to_a_different_users_shelf(
    client,
):
    """TC-091: the default 50-book cap is a single app-wide setting, not set
    per user.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "bob@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "bob@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    shelf_response = client.post(
        "/api/shelves",
        {"name": "SciFi"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    for i in range(1, 50):
        seed_response = client.post(
            f"/api/shelves/{shelf_id}/books",
            {"title": f"Book-{i:02d}", "author": "Author B"},
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {tok}",
        )
        assert seed_response.status_code == 201

    book_50_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Book-50", "author": "Author B"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert book_50_response.status_code == 201

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    assert len(books_response.json()) == 50

    book_51_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Book-51", "author": "Author B"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert book_51_response.status_code == 409
    assert "shelf is full" in book_51_response.json()["message"].lower()

    final_books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert final_books_response.status_code == 200
    final_books = final_books_response.json()
    assert len(final_books) == 50
    assert not any(b["title"] == "Book-51" for b in final_books)


@pytest.mark.django_db
@override_settings(MAX_BOOKS_PER_SHELF=3)
def test_tc093_operator_configured_limit_is_enforced_for_one_user(client):
    """TC-093: when MAX_BOOKS_PER_SHELF is set to a different value, the
    shelf is full at that value.
    """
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
        {"name": "Thrillers"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    thriller_1_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Thriller-1", "author": "Author T"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert thriller_1_response.status_code == 201

    thriller_2_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Thriller-2", "author": "Author T"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert thriller_2_response.status_code == 201

    thriller_3_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Thriller-3", "author": "Author T"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert thriller_3_response.status_code == 201

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    assert len(books_response.json()) == 3

    thriller_4_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Thriller-4", "author": "Author T"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert thriller_4_response.status_code == 409
    assert "shelf is full" in thriller_4_response.json()["message"].lower()

    final_books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert final_books_response.status_code == 200
    final_books = final_books_response.json()
    assert len(final_books) == 3
    assert not any(b["title"] == "Thriller-4" for b in final_books)


@pytest.mark.django_db
@override_settings(MAX_BOOKS_PER_SHELF=3)
def test_tc094_operator_configured_limit_applies_the_same_way_to_another_users_shelf(
    client,
):
    """TC-094: the new limit is applied uniformly to all users and shelves,
    not per-user or per-shelf.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "dave@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "dave@example.com", "password": pw},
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

    mystery_1_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Mystery-1", "author": "Author M"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert mystery_1_response.status_code == 201

    mystery_2_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Mystery-2", "author": "Author M"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert mystery_2_response.status_code == 201

    mystery_3_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Mystery-3", "author": "Author M"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert mystery_3_response.status_code == 201

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    assert len(books_response.json()) == 3

    mystery_4_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Mystery-4", "author": "Author M"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert mystery_4_response.status_code == 409
    assert "shelf is full" in mystery_4_response.json()["message"].lower()

    final_books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert final_books_response.status_code == 200
    final_books = final_books_response.json()
    assert len(final_books) == 3
    assert not any(b["title"] == "Mystery-4" for b in final_books)
