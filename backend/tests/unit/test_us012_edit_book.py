"""Unit tests for PATCH /api/books/{id}: editing a book's title and author (US-012)."""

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
def test_ac028_edits_title_and_author_with_valid_values() -> None:
    user = User.objects.create(email="maria@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Classics")
    book = Book.objects.create(shelf=shelf, title="Old Title", author="Old Author", is_read=False)

    request = _signed_in_patch(
        user, book.id, {"title": "Brave New World", "author": "Aldous Huxley"}
    )
    response = api_books_by_id(request, str(book.id))

    assert response.status_code == 200
    assert response.data["title"] == "Brave New World"
    assert response.data["author"] == "Aldous Huxley"
    book.refresh_from_db()
    assert book.title == "Brave New World"
    assert book.author == "Aldous Huxley"


@pytest.mark.django_db
def test_ac028_rejects_editing_a_book_not_owned_by_the_user_with_404() -> None:
    owner = User.objects.create(email="carlos@example.com", password_hash="x")
    other = User.objects.create(email="maria@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=owner, name="Classics")
    book = Book.objects.create(
        shelf=shelf, title="Original Title", author="Original Author", is_read=False
    )

    request = _signed_in_patch(other, book.id, {"title": "Hacked Title", "author": "Hacked Author"})
    response = api_books_by_id(request, str(book.id))

    assert response.status_code == 404
    assert response.data["code"] == "book_not_found"
    book.refresh_from_db()
    assert book.title == "Original Title"
    assert book.author == "Original Author"


@pytest.mark.django_db
def test_ac035_editing_a_not_owned_book_is_refused_and_leaves_it_unchanged() -> None:
    owner = User.objects.create(email="carlos@example.com", password_hash="x")
    other = User.objects.create(email="maria@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=owner, name="Classics")
    book = Book.objects.create(
        shelf=shelf, title="Foundation", author="Isaac Asimov", is_read=False
    )

    request = _signed_in_patch(
        other, book.id, {"title": "Changed Title", "author": "Changed Author"}
    )
    response = api_books_by_id(request, str(book.id))

    assert response.status_code == 404
    assert set(response.data.keys()) == {"code", "message"}
    assert "Foundation" not in str(response.data)
    book.refresh_from_db()
    assert book.title == "Foundation"
    assert book.author == "Isaac Asimov"


@pytest.mark.django_db
def test_ac029_rejects_an_empty_title_and_keeps_the_book_unchanged() -> None:
    user = User.objects.create(email="maria@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Classics")
    book = Book.objects.create(shelf=shelf, title="Dune", author="Frank Herbert", is_read=False)

    request = _signed_in_patch(user, book.id, {"title": "", "author": "Frank Herbert"})
    response = api_books_by_id(request, str(book.id))

    assert response.status_code == 400
    assert response.data["code"] == "book_fields_invalid"
    book.refresh_from_db()
    assert book.title == "Dune"
    assert book.author == "Frank Herbert"


@pytest.mark.django_db
def test_ac029_rejects_an_empty_author_and_keeps_the_book_unchanged() -> None:
    user = User.objects.create(email="maria@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Classics")
    book = Book.objects.create(shelf=shelf, title="1984", author="George Orwell", is_read=False)

    request = _signed_in_patch(user, book.id, {"title": "1984", "author": ""})
    response = api_books_by_id(request, str(book.id))

    assert response.status_code == 400
    assert response.data["code"] == "book_fields_invalid"
    book.refresh_from_db()
    assert book.title == "1984"
    assert book.author == "George Orwell"


@pytest.mark.django_db
def test_ac029_rejects_a_request_with_neither_title_nor_author_via_service() -> None:
    user = User.objects.create(email="maria@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Classics")
    book = Book.objects.create(shelf=shelf, title="Dune", author="Frank Herbert", is_read=False)

    with pytest.raises(BookServiceError) as exc_info:
        update_book(book, {"title": "", "author": ""})

    assert exc_info.value.error["code"] == "book_fields_invalid"
