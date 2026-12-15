"""Unit tests for GET /api/shelves: listing the signed-in user's shelves (US-006)."""

import secrets

import pytest
from django.conf import settings
from django.test import override_settings
from rest_framework.test import APIRequestFactory

from app.api.api import api_shelves, api_shelves_by_id_books
from app.models import AuthToken, Book, Shelf, User
from app.shelves.service import create_shelf

factory = APIRequestFactory()


def _signed_in_get(user: User):
    tok = AuthToken.objects.create(key=secrets.token_urlsafe(32), user=user)
    request = factory.get("/api/shelves")
    request.META["HTTP_AUTHORIZATION"] = f"Bearer {tok.key}"
    return request


def _signed_in_get_books(user: User, shelf_id: int):
    tok = AuthToken.objects.create(key=secrets.token_urlsafe(32), user=user)
    request = factory.get(f"/api/shelves/{shelf_id}/books")
    request.META["HTTP_AUTHORIZATION"] = f"Bearer {tok.key}"
    return request


def _signed_in_post(user: User, shelf_id: int, data: dict):
    tok = AuthToken.objects.create(key=secrets.token_urlsafe(32), user=user)
    request = factory.post(f"/api/shelves/{shelf_id}/books", data, format="json")
    request.META["HTTP_AUTHORIZATION"] = f"Bearer {tok.key}"
    return request


@pytest.mark.django_db
def test_ac013_lists_the_signed_in_users_shelves() -> None:
    user = User.objects.create(email="mia@example.com", password_hash="x")
    create_shelf(user, {"name": "Fantasy"})
    create_shelf(user, {"name": "Sci-Fi"})

    response = api_shelves(_signed_in_get(user))

    assert response.status_code == 200
    names = [shelf["name"] for shelf in response.data]
    assert names == ["Fantasy", "Sci-Fi"]


@pytest.mark.django_db
def test_ac013_only_lists_shelves_owned_by_the_signed_in_user() -> None:
    mia = User.objects.create(email="mia@example.com", password_hash="x")
    liam = User.objects.create(email="liam@example.com", password_hash="x")
    create_shelf(mia, {"name": "Fantasy"})
    create_shelf(liam, {"name": "Comics"})

    response = api_shelves(_signed_in_get(mia))

    assert response.status_code == 200
    names = [shelf["name"] for shelf in response.data]
    assert names == ["Fantasy"]


@pytest.mark.django_db
def test_ac013_each_shelf_includes_an_id_to_open_it() -> None:
    user = User.objects.create(email="mia@example.com", password_hash="x")
    shelf = create_shelf(user, {"name": "Fantasy"})

    response = api_shelves(_signed_in_get(user))

    assert response.status_code == 200
    assert response.data[0]["id"] == shelf.id


@pytest.mark.django_db
def test_ac014_returns_an_empty_list_for_a_user_with_no_shelves() -> None:
    user = User.objects.create(email="noah@example.com", password_hash="x")

    response = api_shelves(_signed_in_get(user))

    assert response.status_code == 200
    assert response.data == []


@pytest.mark.django_db
def test_ac033_shelves_and_their_books_are_scoped_to_their_owner() -> None:
    alice = User.objects.create(email="alice@example.com", password_hash="x")
    bob = User.objects.create(email="bob@example.com", password_hash="x")
    alice_shelf = create_shelf(alice, {"name": "Fantasy Favorites"})
    Book.objects.create(shelf=alice_shelf, title="Dune", author="Frank Herbert")
    bob_shelf = create_shelf(bob, {"name": "Sci-Fi Reads"})
    Book.objects.create(shelf=bob_shelf, title="Foundation", author="Isaac Asimov")

    shelves_response = api_shelves(_signed_in_get(alice))
    assert shelves_response.status_code == 200
    names = [shelf["name"] for shelf in shelves_response.data]
    assert names == ["Fantasy Favorites"]

    books_response = api_shelves_by_id_books(
        _signed_in_get_books(alice, alice_shelf.id), str(alice_shelf.id)
    )
    assert books_response.status_code == 200
    titles = [book["title"] for book in books_response.data]
    assert titles == ["Dune"]


@pytest.mark.django_db
def test_ac013_rejects_a_request_without_a_session() -> None:
    request = factory.get("/api/shelves")

    response = api_shelves(request)

    assert response.status_code == 401
    assert response.data["code"] == "session_invalid"


@pytest.mark.django_db
def test_ac038_default_setting_caps_every_shelf_at_50_books() -> None:
    assert settings.MAX_BOOKS_PER_SHELF == 50

    user = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Classics")
    for n in range(1, 50):
        Book.objects.create(shelf=shelf, title=f"Book-{n:02d}", author="Author A")

    ok = api_shelves_by_id_books(
        _signed_in_post(user, shelf.id, {"title": "Book-50", "author": "Author A"}), str(shelf.id)
    )
    assert ok.status_code == 201
    assert shelf.books.count() == 50

    full = api_shelves_by_id_books(
        _signed_in_post(user, shelf.id, {"title": "Book-51", "author": "Author A"}), str(shelf.id)
    )
    assert full.status_code == 409
    assert full.data["code"] == "shelf_full"
    assert shelf.books.count() == 50


@pytest.mark.django_db
def test_ac038_default_limit_applies_the_same_way_to_a_different_users_shelf() -> None:
    user = User.objects.create(email="bob@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="SciFi")
    for n in range(1, 50):
        Book.objects.create(shelf=shelf, title=f"Book-{n:02d}", author="Author B")

    ok = api_shelves_by_id_books(
        _signed_in_post(user, shelf.id, {"title": "Book-50", "author": "Author B"}), str(shelf.id)
    )
    assert ok.status_code == 201

    full = api_shelves_by_id_books(
        _signed_in_post(user, shelf.id, {"title": "Book-51", "author": "Author B"}), str(shelf.id)
    )
    assert full.status_code == 409
    assert full.data["code"] == "shelf_full"
    assert shelf.books.count() == 50


@pytest.mark.django_db
@override_settings(MAX_BOOKS_PER_SHELF=3)
def test_ac039_operator_configured_limit_is_enforced_for_one_user() -> None:
    user = User.objects.create(email="carol@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Thrillers")

    for n in range(1, 4):
        response = api_shelves_by_id_books(
            _signed_in_post(user, shelf.id, {"title": f"Thriller-{n}", "author": "Author T"}),
            str(shelf.id),
        )
        assert response.status_code == 201

    assert shelf.books.count() == 3

    full = api_shelves_by_id_books(
        _signed_in_post(user, shelf.id, {"title": "Thriller-4", "author": "Author T"}),
        str(shelf.id),
    )
    assert full.status_code == 409
    assert full.data["code"] == "shelf_full"
    assert shelf.books.count() == 3


@pytest.mark.django_db
@override_settings(MAX_BOOKS_PER_SHELF=3)
def test_ac039_operator_configured_limit_applies_uniformly_to_another_users_shelf() -> None:
    user = User.objects.create(email="dave@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Mystery")

    for n in range(1, 4):
        response = api_shelves_by_id_books(
            _signed_in_post(user, shelf.id, {"title": f"Mystery-{n}", "author": "Author M"}),
            str(shelf.id),
        )
        assert response.status_code == 201

    assert shelf.books.count() == 3

    full = api_shelves_by_id_books(
        _signed_in_post(user, shelf.id, {"title": "Mystery-4", "author": "Author M"}),
        str(shelf.id),
    )
    assert full.status_code == 409
    assert full.data["code"] == "shelf_full"
    assert shelf.books.count() == 3
