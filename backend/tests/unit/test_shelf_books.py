"""Unit tests for GET /api/shelves/{id}/books: listing a shelf's books (US-010)."""

import secrets

import pytest
from rest_framework.test import APIRequestFactory

from app.api.api import api_shelves_by_id_books
from app.models import AuthToken, Book, Shelf, User

factory = APIRequestFactory()


def _signed_in_get(user: User, shelf_id: int):
    tok = AuthToken.objects.create(key=secrets.token_urlsafe(32), user=user)
    request = factory.get(f"/api/shelves/{shelf_id}/books")
    request.META["HTTP_AUTHORIZATION"] = f"Bearer {tok.key}"
    return request


@pytest.mark.django_db
def test_ac024_lists_books_newest_added_first() -> None:
    user = User.objects.create(email="maria@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Sci-Fi")
    Book.objects.create(shelf=shelf, title="Dune", author="Frank Herbert", is_read=True)
    Book.objects.create(shelf=shelf, title="Foundation", author="Isaac Asimov", is_read=False)
    Book.objects.create(shelf=shelf, title="Neuromancer", author="William Gibson", is_read=False)

    request = _signed_in_get(user, shelf.id)
    response = api_shelves_by_id_books(request, str(shelf.id))

    assert response.status_code == 200
    titles = [book["title"] for book in response.data]
    assert titles == ["Neuromancer", "Foundation", "Dune"]


@pytest.mark.django_db
def test_ac024_each_book_shows_title_author_and_read_status() -> None:
    user = User.objects.create(email="maria2@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Sci-Fi2")
    Book.objects.create(shelf=shelf, title="Dune", author="Frank Herbert", is_read=True)

    request = _signed_in_get(user, shelf.id)
    response = api_shelves_by_id_books(request, str(shelf.id))

    assert response.status_code == 200
    book = response.data[0]
    assert book["title"] == "Dune"
    assert book["author"] == "Frank Herbert"
    assert book["is_read"] is True


@pytest.mark.django_db
def test_ac025_returns_an_empty_list_for_a_shelf_with_no_books() -> None:
    user = User.objects.create(email="maria3@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Wishlist")

    request = _signed_in_get(user, shelf.id)
    response = api_shelves_by_id_books(request, str(shelf.id))

    assert response.status_code == 200
    assert response.data == []


@pytest.mark.django_db
def test_ac024_rejects_listing_books_of_a_shelf_not_owned_by_the_caller() -> None:
    owner = User.objects.create(email="luis@example.com", password_hash="x")
    other = User.objects.create(email="maria4@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=owner, name="Mystery")
    Book.objects.create(shelf=shelf, title="Secret", author="Nobody")

    request = _signed_in_get(other, shelf.id)
    response = api_shelves_by_id_books(request, str(shelf.id))

    assert response.status_code == 404
    assert response.data["code"] == "shelf_not_found"


@pytest.mark.django_db
def test_ac034_listing_a_not_owned_shelfs_books_reveals_no_detail() -> None:
    owner = User.objects.create(email="bob@example.com", password_hash="x")
    other = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=owner, name="Sci-Fi Reads")
    Book.objects.create(shelf=shelf, title="Foundation", author="Isaac Asimov")

    request = _signed_in_get(other, shelf.id)
    response = api_shelves_by_id_books(request, str(shelf.id))

    assert response.status_code == 404
    assert set(response.data.keys()) == {"code", "message"}
    assert "Sci-Fi Reads" not in str(response.data)
    assert "Foundation" not in str(response.data)
    assert "Isaac Asimov" not in str(response.data)


@pytest.mark.django_db
def test_ac024_rejects_listing_books_without_a_session() -> None:
    owner = User.objects.create(email="nina@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=owner, name="Fiction")

    request = factory.get(f"/api/shelves/{shelf.id}/books")
    response = api_shelves_by_id_books(request, str(shelf.id))

    assert response.status_code == 401
