"""Unit tests for DELETE /api/books/{id}: permanently deleting a book (US-013)."""

import secrets

import pytest
from rest_framework.test import APIRequestFactory

from app.api.api import api_books_by_id
from app.books.service import delete_book
from app.models import AuthToken, Book, Shelf, User

factory = APIRequestFactory()


def _signed_in_delete(user: User, book_id: int):
    tok = AuthToken.objects.create(key=secrets.token_urlsafe(32), user=user)
    request = factory.delete(f"/api/books/{book_id}")
    request.META["HTTP_AUTHORIZATION"] = f"Bearer {tok.key}"
    return request


@pytest.mark.django_db
def test_ac031_permanently_deletes_an_owned_book() -> None:
    user = User.objects.create(email="dana@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="To Read")
    book = Book.objects.create(shelf=shelf, title="1984", author="George Orwell")

    request = _signed_in_delete(user, book.id)
    response = api_books_by_id(request, str(book.id))

    assert response.status_code == 200
    assert response.data["deleted"] is True
    assert not Book.objects.filter(pk=book.id).exists()


@pytest.mark.django_db
def test_ac031_deleting_one_book_leaves_others_on_the_shelf_untouched() -> None:
    user = User.objects.create(email="dana@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="To Read")
    book = Book.objects.create(shelf=shelf, title="1984", author="George Orwell")
    other_book = Book.objects.create(shelf=shelf, title="The Hobbit", author="J.R.R. Tolkien")

    request = _signed_in_delete(user, book.id)
    api_books_by_id(request, str(book.id))

    assert Book.objects.filter(pk=other_book.id).exists()


@pytest.mark.django_db
def test_ac031_rejects_a_not_owned_book_with_404_and_leaves_it_intact() -> None:
    owner = User.objects.create(email="eve@example.com", password_hash="x")
    other = User.objects.create(email="dana@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=owner, name="Classics")
    book = Book.objects.create(shelf=shelf, title="Dune", author="Frank Herbert")

    request = _signed_in_delete(other, book.id)
    response = api_books_by_id(request, str(book.id))

    assert response.status_code == 404
    assert response.data["code"] == "book_not_found"
    assert Book.objects.filter(pk=book.id).exists()


@pytest.mark.django_db
def test_ac034_deleting_a_not_owned_book_reveals_no_detail_about_it() -> None:
    owner = User.objects.create(email="bob@example.com", password_hash="x")
    other = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=owner, name="Sci-Fi Reads")
    book = Book.objects.create(shelf=shelf, title="Foundation", author="Isaac Asimov")

    request = _signed_in_delete(other, book.id)
    response = api_books_by_id(request, str(book.id))

    assert response.status_code == 404
    assert set(response.data.keys()) == {"code", "message"}
    assert "Foundation" not in str(response.data)
    assert "Isaac Asimov" not in str(response.data)
    assert Book.objects.filter(pk=book.id, title="Foundation", author="Isaac Asimov").exists()


@pytest.mark.django_db
def test_ac031_rejects_delete_without_a_session() -> None:
    user = User.objects.create(email="dana@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="To Read")
    book = Book.objects.create(shelf=shelf, title="1984", author="George Orwell")

    request = factory.delete(f"/api/books/{book.id}")
    response = api_books_by_id(request, str(book.id))

    assert response.status_code == 401
    assert Book.objects.filter(pk=book.id).exists()


@pytest.mark.django_db
def test_delete_book_service_removes_the_row() -> None:
    user = User.objects.create(email="dana@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="To Read")
    book = Book.objects.create(shelf=shelf, title="1984", author="George Orwell")

    delete_book(book)

    assert not Book.objects.filter(pk=book.id).exists()
