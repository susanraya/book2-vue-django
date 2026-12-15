"""Business logic for POST /api/shelves: creating a shelf (US-005).

Kept separate from the view so the validation and uniqueness rules (AC-010,
AC-011, AC-012) can be unit tested without going through the HTTP layer.
"""

from django.db import IntegrityError

from app.errors import SHELF_NAME_REQUIRED, SHELF_NAME_TAKEN, SHELF_NAME_TOO_LONG
from app.models import Shelf, User
from app.serializers import ShelfRequest


class ShelfServiceError(Exception):
    """Raised when a shelf cannot be created; carries the error dict to return."""

    def __init__(self, error: dict) -> None:
        self.error = error
        super().__init__(error["message"])


def create_shelf(user: User, data: dict) -> Shelf:
    """Validate `data` against ShelfRequest and create a shelf owned by `user`.

    Raises ShelfServiceError with the matching error code when the name is missing
    or blank (AC-012, shelf_name_required), longer than 100 characters (AC-012,
    shelf_name_too_long), or already used by this user (AC-011, shelf_name_taken).
    On success the shelf is created and visible in the user's list (AC-010).
    """
    serializer = ShelfRequest(data=data)
    if not serializer.is_valid():
        errors = serializer.errors
        if "name" in errors:
            codes = [getattr(detail, "code", None) for detail in errors["name"]]
            if "max_length" in codes:
                raise ShelfServiceError(SHELF_NAME_TOO_LONG)
        raise ShelfServiceError(SHELF_NAME_REQUIRED)

    name = serializer.validated_data["name"]
    if Shelf.objects.filter(user=user, name=name).exists():
        raise ShelfServiceError(SHELF_NAME_TAKEN)

    try:
        return Shelf.objects.create(user=user, name=name)
    except IntegrityError as exc:
        raise ShelfServiceError(SHELF_NAME_TAKEN) from exc
