"""Unit tests for PATCH /api/books/{id}: toggling a book's read status (US-011)."""

import secrets

import pytest
from rest_framework.test import APIRequestFactory

from app.api.api import api_books_by_id
from app.books.service import BookServiceError, update_book
from app.models import AuthToken, Book, Shelf, User

factory = APIRequestFactory()


def _signed_in_patch(user: User, book_id: int, data: dict):
    tok = AuthToken.objects.create(key=secrets.token_urlsafe(32), user=user)
    request = factory.patch(f"/api/books/{book_id}", data, format="json")
    request.META["HTTP_AUTHORIZATION"] = f"Bearer {tok.key}"
    return request


@pytest.mark.django_db
def test_ac026_marks_a_not_read_book_as_read_and_returns_the_new_status() -> None:
    user = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Fiction")
    book = Book.objects.create(shelf=shelf, title="Dune", author="Frank Herbert", is_read=False)

    request = _signed_in_patch(user, book.id, {"is_read": True})
    response = api_books_by_id(request, str(book.id))

    assert response.status_code == 200
    assert response.data["is_read"] is True
    book.refresh_from_db()
    assert book.is_read is True


@pytest.mark.django_db
def test_ac026_rejects_marking_a_not_owned_book_as_read_with_404() -> None:
    owner = User.objects.create(email="bob@example.com", password_hash="x")
    other = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=owner, name="Sci-Fi")
    book = Book.objects.create(
        shelf=shelf, title="Foundation", author="Isaac Asimov", is_read=False
    )

    request = _signed_in_patch(other, book.id, {"is_read": True})
    response = api_books_by_id(request, str(book.id))

    assert response.status_code == 404
    assert response.data["code"] == "book_not_found"
    book.refresh_from_db()
    assert book.is_read is False


@pytest.mark.django_db
def test_ac027_marks_a_read_book_as_not_read_and_returns_the_new_status() -> None:
    user = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Nonfiction")
    book = Book.objects.create(
        shelf=shelf, title="Sapiens", author="Yuval Noah Harari", is_read=True
    )

    request = _signed_in_patch(user, book.id, {"is_read": False})
    response = api_books_by_id(request, str(book.id))

    assert response.status_code == 200
    assert response.data["is_read"] is False
    book.refresh_from_db()
    assert book.is_read is False


@pytest.mark.django_db
def test_ac027_rejects_marking_a_not_owned_book_as_not_read_with_404() -> None:
    owner = User.objects.create(email="bob@example.com", password_hash="x")
    other = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=owner, name="Sci-Fi")
    book = Book.objects.create(shelf=shelf, title="Foundation", author="Isaac Asimov", is_read=True)

    request = _signed_in_patch(other, book.id, {"is_read": False})
    response = api_books_by_id(request, str(book.id))

    assert response.status_code == 404
    assert response.data["code"] == "book_not_found"
    book.refresh_from_db()
    assert book.is_read is True


@pytest.mark.django_db
def test_ac035_toggling_a_not_owned_books_read_status_is_refused_and_unchanged() -> None:
    owner = User.objects.create(email="bob@example.com", password_hash="x")
    other = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=owner, name="Sci-Fi Reads")
    book = Book.objects.create(
        shelf=shelf, title="Foundation", author="Isaac Asimov", is_read=False
    )

    request = _signed_in_patch(other, book.id, {"is_read": True})
    response = api_books_by_id(request, str(book.id))

    assert response.status_code == 404
    assert set(response.data.keys()) == {"code", "message"}
    assert "Foundation" not in str(response.data)
    book.refresh_from_db()
    assert book.is_read is False


@pytest.mark.django_db
def test_toggling_read_leaves_title_and_author_unchanged() -> None:
    user = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Fiction")
    book = Book.objects.create(shelf=shelf, title="Dune", author="Frank Herbert", is_read=False)

    request = _signed_in_patch(user, book.id, {"is_read": True})
    api_books_by_id(request, str(book.id))

    book.refresh_from_db()
    assert book.title == "Dune"
    assert book.author == "Frank Herbert"


@pytest.mark.django_db
def test_can_edit_title_and_author_together_with_is_read() -> None:
    user = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Fiction")
    book = Book.objects.create(shelf=shelf, title="Dune", author="Frank Herbert", is_read=False)

    updated = update_book(
        book, {"title": "Dune (new edition)", "author": "Frank Herbert", "is_read": True}
    )

    assert updated.title == "Dune (new edition)"
    assert updated.is_read is True


@pytest.mark.django_db
def test_rejects_a_title_with_no_author() -> None:
    user = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Fiction")
    book = Book.objects.create(shelf=shelf, title="Dune", author="Frank Herbert", is_read=False)

    with pytest.raises(BookServiceError) as exc_info:
        update_book(book, {"title": "New Title"})

    assert exc_info.value.error["code"] == "book_fields_invalid"
