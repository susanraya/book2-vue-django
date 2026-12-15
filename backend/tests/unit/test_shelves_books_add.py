"""Unit tests for POST /api/shelves/{id}/books: adding a book to a shelf (US-009)."""

import secrets

import pytest
from django.conf import settings
from rest_framework.test import APIRequestFactory

from app.api.api import api_shelves_by_id_books
from app.models import AuthToken, Book, Shelf, User

factory = APIRequestFactory()


def _signed_in_post(user: User, shelf_id: int, data: dict):
    tok = AuthToken.objects.create(key=secrets.token_urlsafe(32), user=user)
    request = factory.post(f"/api/shelves/{shelf_id}/books", data, format="json")
    request.META["HTTP_AUTHORIZATION"] = f"Bearer {tok.key}"
    return request


@pytest.mark.django_db
def test_ac021_adds_a_book_with_title_and_author_and_defaults_to_not_read() -> None:
    user = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Fantasy")

    request = _signed_in_post(user, shelf.id, {"title": "Dune", "author": "Frank Herbert"})
    response = api_shelves_by_id_books(request, str(shelf.id))

    assert response.status_code == 201
    assert response.data["title"] == "Dune"
    assert response.data["author"] == "Frank Herbert"
    assert response.data["is_read"] is False
    assert Book.objects.filter(shelf=shelf, title="Dune", author="Frank Herbert").count() == 1


@pytest.mark.django_db
def test_ac021_added_book_appears_in_the_shelfs_book_list() -> None:
    user = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Fantasy")

    request = _signed_in_post(user, shelf.id, {"title": "Dune", "author": "Frank Herbert"})
    api_shelves_by_id_books(request, str(shelf.id))

    assert shelf.books.count() == 1


@pytest.mark.django_db
def test_ac022_rejects_a_missing_title() -> None:
    user = User.objects.create(email="carol@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Mystery")

    request = _signed_in_post(user, shelf.id, {"title": "", "author": "Agatha Christie"})
    response = api_shelves_by_id_books(request, str(shelf.id))

    assert response.status_code == 400
    assert response.data["code"] == "book_fields_invalid"
    assert shelf.books.count() == 0


@pytest.mark.django_db
def test_ac022_rejects_a_missing_author() -> None:
    user = User.objects.create(email="carol2@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Mystery2")

    request = _signed_in_post(user, shelf.id, {"title": "Murder on the Links", "author": ""})
    response = api_shelves_by_id_books(request, str(shelf.id))

    assert response.status_code == 400
    assert response.data["code"] == "book_fields_invalid"
    assert shelf.books.count() == 0


@pytest.mark.django_db
def test_ac022_rejects_a_request_with_neither_title_nor_author() -> None:
    user = User.objects.create(email="dave@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Sci-Fi")

    request = _signed_in_post(user, shelf.id, {})
    response = api_shelves_by_id_books(request, str(shelf.id))

    assert response.status_code == 400
    assert response.data["code"] == "book_fields_invalid"
    assert shelf.books.count() == 0


@pytest.mark.django_db
def test_ac023_rejects_adding_a_book_when_the_shelf_is_at_the_limit() -> None:
    user = User.objects.create(email="erin@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Classics")
    for n in range(1, settings.MAX_BOOKS_PER_SHELF + 1):
        Book.objects.create(shelf=shelf, title=f"Book{n}", author=f"Author{n}")

    request = _signed_in_post(user, shelf.id, {"title": "Book51", "author": "Author51"})
    response = api_shelves_by_id_books(request, str(shelf.id))

    assert response.status_code == 409
    assert response.data["code"] == "shelf_full"
    assert shelf.books.count() == settings.MAX_BOOKS_PER_SHELF
    assert not Book.objects.filter(shelf=shelf, title="Book51").exists()


@pytest.mark.django_db
def test_ac023_allows_adding_a_book_when_the_shelf_is_one_below_the_limit() -> None:
    user = User.objects.create(email="frank@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Almost Full")
    for n in range(1, settings.MAX_BOOKS_PER_SHELF):
        Book.objects.create(shelf=shelf, title=f"Book{n}", author=f"Author{n}")

    request = _signed_in_post(user, shelf.id, {"title": "LastBook", "author": "LastAuthor"})
    response = api_shelves_by_id_books(request, str(shelf.id))

    assert response.status_code == 201
    assert shelf.books.count() == settings.MAX_BOOKS_PER_SHELF


@pytest.mark.django_db
def test_rejects_adding_a_book_to_a_shelf_owned_by_another_user() -> None:
    owner = User.objects.create(email="owner@example.com", password_hash="x")
    other = User.objects.create(email="other@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=owner, name="Owners Shelf")

    request = _signed_in_post(other, shelf.id, {"title": "Dune", "author": "Frank Herbert"})
    response = api_shelves_by_id_books(request, str(shelf.id))

    assert response.status_code == 404
    assert response.data["code"] == "shelf_not_found"
    assert shelf.books.count() == 0


@pytest.mark.django_db
def test_ac035_adding_a_book_to_a_not_owned_shelf_reveals_no_detail_and_adds_nothing() -> None:
    owner = User.objects.create(email="bob@example.com", password_hash="x")
    other = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=owner, name="Sci-Fi Reads")
    Book.objects.create(shelf=shelf, title="Foundation", author="Isaac Asimov")

    request = _signed_in_post(other, shelf.id, {"title": "Intruder Book", "author": "Nobody"})
    response = api_shelves_by_id_books(request, str(shelf.id))

    assert response.status_code == 404
    assert set(response.data.keys()) == {"code", "message"}
    assert "Sci-Fi Reads" not in str(response.data)
    assert shelf.books.count() == 1
    assert not Book.objects.filter(title="Intruder Book").exists()
