"""Unit tests for DELETE /api/shelves/{id}: deleting a shelf and its books (US-008)."""

import secrets

import pytest
from rest_framework.test import APIRequestFactory

from app.api.api import api_shelves_by_id
from app.models import AuthToken, Book, Shelf, User

factory = APIRequestFactory()


def _signed_in_delete(user: User, shelf_id: int):
    tok = AuthToken.objects.create(key=secrets.token_urlsafe(32), user=user)
    request = factory.delete(f"/api/shelves/{shelf_id}")
    request.META["HTTP_AUTHORIZATION"] = f"Bearer {tok.key}"
    return request


@pytest.mark.django_db
def test_ac019_deletes_a_shelf_and_permanently_removes_its_books() -> None:
    user = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Sci-Fi Favorites")
    book1 = Book.objects.create(shelf=shelf, title="Dune", author="Frank Herbert")
    book2 = Book.objects.create(shelf=shelf, title="Foundation", author="Isaac Asimov")

    request = _signed_in_delete(user, shelf.id)
    response = api_shelves_by_id(request, str(shelf.id))

    assert response.status_code == 204
    assert not Shelf.objects.filter(pk=shelf.id).exists()
    assert not Book.objects.filter(pk=book1.id).exists()
    assert not Book.objects.filter(pk=book2.id).exists()


@pytest.mark.django_db
def test_ac019_deleting_a_shelf_leaves_other_shelves_and_books_untouched() -> None:
    user = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Sci-Fi Favorites")
    Book.objects.create(shelf=shelf, title="Dune", author="Frank Herbert")
    other_shelf = Shelf.objects.create(user=user, name="Mystery Picks")
    other_book = Book.objects.create(shelf=other_shelf, title="Gone Girl", author="Gillian Flynn")

    request = _signed_in_delete(user, shelf.id)
    api_shelves_by_id(request, str(shelf.id))

    assert Shelf.objects.filter(pk=other_shelf.id).exists()
    assert Book.objects.filter(pk=other_book.id).exists()


@pytest.mark.django_db
def test_ac019_rejects_a_not_owned_shelf_with_404_and_leaves_it_intact() -> None:
    owner = User.objects.create(email="alice@example.com", password_hash="x")
    other = User.objects.create(email="bob@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=owner, name="Sci-Fi Favorites")
    book = Book.objects.create(shelf=shelf, title="Dune", author="Frank Herbert")

    request = _signed_in_delete(other, shelf.id)
    response = api_shelves_by_id(request, str(shelf.id))

    assert response.status_code == 404
    assert response.data["code"] == "shelf_not_found"
    assert Shelf.objects.filter(pk=shelf.id).exists()
    assert Book.objects.filter(pk=book.id).exists()


@pytest.mark.django_db
def test_ac034_deleting_a_not_owned_shelf_reveals_no_detail_about_it() -> None:
    owner = User.objects.create(email="bob@example.com", password_hash="x")
    other = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=owner, name="Sci-Fi Reads")
    Book.objects.create(shelf=shelf, title="Foundation", author="Isaac Asimov")

    request = _signed_in_delete(other, shelf.id)
    response = api_shelves_by_id(request, str(shelf.id))

    assert response.status_code == 404
    assert set(response.data.keys()) == {"code", "message"}
    assert "Sci-Fi Reads" not in str(response.data)
    assert "Foundation" not in str(response.data)


@pytest.mark.django_db
def test_ac035_deleting_a_not_owned_shelf_leaves_it_and_its_book_intact() -> None:
    owner = User.objects.create(email="bob@example.com", password_hash="x")
    other = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=owner, name="Sci-Fi Reads")
    book = Book.objects.create(shelf=shelf, title="Foundation", author="Isaac Asimov")

    request = _signed_in_delete(other, shelf.id)
    api_shelves_by_id(request, str(shelf.id))

    shelf.refresh_from_db()
    assert shelf.name == "Sci-Fi Reads"
    assert Book.objects.filter(pk=book.id, shelf=shelf).exists()


@pytest.mark.django_db
def test_ac019_rejects_delete_without_a_session() -> None:
    user = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Sci-Fi Favorites")

    request = factory.delete(f"/api/shelves/{shelf.id}")
    response = api_shelves_by_id(request, str(shelf.id))

    assert response.status_code == 401
    assert Shelf.objects.filter(pk=shelf.id).exists()
