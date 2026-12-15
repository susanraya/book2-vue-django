"""Business logic for PATCH /api/books/{id}: editing a book and toggling its
read status (US-011).

Kept separate from the view so the validation rules (AC-026, AC-027) can be
unit tested without going through the HTTP layer.
"""

from app.errors import BOOK_FIELDS_REQUIRED
from app.models import Book
from app.serializers import BookPatchRequest


class BookServiceError(Exception):
    """Raised when a book cannot be updated; carries the error dict to return."""

    def __init__(self, error: dict) -> None:
        self.error = error
        super().__init__(error["message"])


def delete_book(book: Book) -> None:
    """Permanently remove `book` from its shelf (AC-031).

    There is no undo or trash: the row is gone from the database once this
    returns. Confirmation is a UI concern; by the time this is called the
    deletion is final.
    """
    book.delete()


def update_book(book: Book, data: dict) -> Book:
    """Validate `data` against BookPatchRequest and apply it to `book`.

    title and author are both optional, but when either is present the other
    must be too, and neither may be blank (book_fields_invalid). is_read may be
    toggled independently (AC-026, AC-027): it changes the book's status and
    the new status is returned by the caller.
    """
    serializer = BookPatchRequest(data=data)
    if not serializer.is_valid():
        raise BookServiceError(BOOK_FIELDS_REQUIRED)

    validated = serializer.validated_data
    has_title = "title" in validated
    has_author = "author" in validated
    if has_title != has_author:
        raise BookServiceError(BOOK_FIELDS_REQUIRED)
    if has_title and (not validated["title"] or not validated["author"]):
        raise BookServiceError(BOOK_FIELDS_REQUIRED)

    update_fields = []
    if has_title:
        book.title = validated["title"]
        book.author = validated["author"]
        update_fields += ["title", "author"]
    if "is_read" in validated:
        book.is_read = validated["is_read"]
        update_fields.append("is_read")
    if update_fields:
        book.save(update_fields=update_fields)

    return book
