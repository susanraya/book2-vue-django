"""Views for API.

Endpoints the approved API spec declares without naming a component that owns them.

Every view is a stub returning a placeholder. The shape comes from the approved
API spec; the behaviour does not exist yet.
"""

import secrets

from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view
from rest_framework.request import Request
from rest_framework.response import Response

from app.errors import (
    EMAIL_ALREADY_REGISTERED,
    EMAIL_INVALID,
    EMAIL_REQUIRED,
    INVALID_CREDENTIALS,
    PASSWORD_REQUIRED,
    SESSION_INVALID,
    SHELF_NAME_REQUIRED,
    SHELF_NAME_TAKEN,
    SHELF_NAME_TOO_LONG,
    SHELF_NOT_FOUND,
    TOKEN_REQUIRED,
)
from app.models import AuthToken, Book, Shelf, User
from app.serializers import (
    BookOut,
    BookPatchRequest,
    BookRequest,
    ErrorOut,
    ShelfOut,
    ShelfRequest,
    SignInRequest,
    SignInResponse,
    SignOutRequest,
    SignOutResponse,
    SignupRequest,
    SignupResponse,
)
from app.shelves.service import ShelfServiceError, create_shelf

# This endpoint has no formally published error schema of its own yet (the
# books story has not been through the API-spec step); the code and message
# below follow the same ErrorOut shape every other endpoint uses.
BOOK_FIELDS_REQUIRED = {
    "status": 400,
    "code": "book_fields_invalid",
    "message": "Title and author are required.",
}
SHELF_FULL = {
    "status": 409,
    "code": "shelf_full",
    "message": "This shelf is full.",
}
BOOK_NOT_FOUND = {
    "status": 404,
    "code": "book_not_found",
    "message": "Book not found.",
}


def _error_response(error: dict) -> Response:
    body = ErrorOut({"code": error["code"], "message": error["message"]}).data
    return Response(body, status=error["status"])


def _authenticated_user(request: Request) -> User | None:
    """Resolve the signed-in user from the `Authorization: Bearer <token>` header.

    Returns None when the header is missing, malformed, or the token does not match
    an active session (AC-008, NFR-002): the caller then refuses the request.
    """
    header = request.headers.get("Authorization", "")
    prefix = "Bearer "
    if not header.startswith(prefix):
        return None
    token = header[len(prefix) :].strip()
    if not token:
        return None
    try:
        return AuthToken.objects.select_related("user").get(key=token).user
    except AuthToken.DoesNotExist:
        return None


@extend_schema(
    methods=["POST"],
    operation_id="post_api_auth_signup",
    request=SignupRequest,
    responses={201: SignupResponse, 400: ErrorOut, 409: ErrorOut},
)
@api_view(["POST"])
def api_auth_signup(request: Request) -> Response:
    """POST: Create an account with email and password; rejects duplicate email, missing fields or malformed email. Password stored only as a hash."""
    serializer = SignupRequest(data=request.data)
    if not serializer.is_valid():
        errors = serializer.errors
        if "email" in errors:
            codes = [getattr(detail, "code", None) for detail in errors["email"]]
            if "required" in codes:
                return _error_response(EMAIL_REQUIRED)
            return _error_response(EMAIL_INVALID)
        if "password" in errors:
            return _error_response(PASSWORD_REQUIRED)
        return _error_response(EMAIL_INVALID)

    email = serializer.validated_data["email"]
    pw = serializer.validated_data["password"]

    if User.objects.filter(email__iexact=email).exists():
        return _error_response(EMAIL_ALREADY_REGISTERED)

    user = User.objects.create(email=email, password_hash=make_password(pw))
    return Response(SignupResponse({"email": user.email}).data, status=201)


@extend_schema(
    methods=["POST"],
    operation_id="post_api_auth_signin",
    request=SignInRequest,
    responses={200: SignInResponse, 401: ErrorOut},
)
@api_view(["POST"])
def api_auth_signin(request: Request) -> Response:
    """POST: Verify credentials and start a session; returns an opaque token in the body. Wrong email or password returns a single generic message."""
    serializer = SignInRequest(data=request.data)
    if not serializer.is_valid():
        return _error_response(INVALID_CREDENTIALS)

    email = serializer.validated_data["email"]
    pw = serializer.validated_data["password"]

    try:
        user = User.objects.get(email__iexact=email)
    except User.DoesNotExist:
        return _error_response(INVALID_CREDENTIALS)

    if not check_password(pw, user.password_hash):
        return _error_response(INVALID_CREDENTIALS)

    tok = AuthToken.objects.create(key=secrets.token_urlsafe(32), user=user)
    return Response(SignInResponse({"token": tok.key}).data, status=200)


@extend_schema(
    methods=["POST"],
    operation_id="post_api_auth_signout",
    request=SignOutRequest,
    responses={200: SignOutResponse, 400: ErrorOut, 401: ErrorOut},
)
@api_view(["POST"])
def api_auth_signout(request: Request) -> Response:
    """POST: End the current session by revoking the opaque token on the server."""
    serializer = SignOutRequest(data=request.data)
    if serializer.is_valid():
        token = serializer.validated_data["token"]
    else:
        header = request.headers.get("Authorization", "")
        prefix = "Bearer "
        token = header[len(prefix) :].strip() if header.startswith(prefix) else ""
        if not token:
            return _error_response(TOKEN_REQUIRED)

    deleted, _ = AuthToken.objects.filter(key=token).delete()
    if deleted == 0:
        return _error_response(SESSION_INVALID)

    return Response(SignOutResponse({"signed_out": True}).data, status=200)


def _shelf_out(shelf: Shelf) -> dict:
    return ShelfOut({"id": shelf.id, "name": shelf.name, "book_count": shelf.books.count()}).data


def _book_out(book: Book) -> dict:
    return BookOut(
        {
            "id": book.id,
            "title": book.title,
            "author": book.author,
            "is_read": book.is_read,
            "read": book.is_read,
        }
    ).data


def _get_owned_shelf(user: User, id: str) -> Shelf | None:
    try:
        shelf_id = int(id)
    except (TypeError, ValueError):
        return None
    try:
        return Shelf.objects.get(pk=shelf_id, user=user)
    except Shelf.DoesNotExist:
        return None


def _get_owned_book(user: User, id: str) -> Book | None:
    try:
        book_id = int(id)
    except (TypeError, ValueError):
        return None
    try:
        return Book.objects.select_related("shelf").get(pk=book_id, shelf__user=user)
    except Book.DoesNotExist:
        return None


@extend_schema(
    methods=["GET"],
    operation_id="get_api_shelves",
    responses={200: ShelfOut(many=True), 401: ErrorOut},
)
@extend_schema(
    methods=["POST"],
    operation_id="post_api_shelves",
    request=ShelfRequest,
    responses={201: ShelfOut, 400: ErrorOut, 401: ErrorOut, 409: ErrorOut},
)
@api_view(["GET", "POST"])
def api_shelves(request: Request) -> Response:
    """GET: List the signed-in user's shelves; empty list for a new user. POST: Create a shelf with a 1-100 character name unique to the user; duplicate returns 'name is taken'."""
    user = _authenticated_user(request)
    if user is None:
        return _error_response(SESSION_INVALID)

    if request.method == "GET":
        shelves = Shelf.objects.filter(user=user).order_by("id")
        return Response([_shelf_out(shelf) for shelf in shelves], status=200)

    try:
        shelf = create_shelf(user, request.data)
    except ShelfServiceError as exc:
        return _error_response(exc.error)
    return Response(_shelf_out(shelf), status=201)


@extend_schema(
    methods=["PATCH"],
    operation_id="patch_api_shelves_by_id",
    request=ShelfRequest,
    responses={
        200: ShelfOut,
        400: ErrorOut,
        401: ErrorOut,
        404: ErrorOut,
        409: ErrorOut,
    },
)
@extend_schema(
    methods=["DELETE"],
    operation_id="delete_api_shelves_by_id",
    responses={204: None, 401: ErrorOut, 404: ErrorOut},
)
@api_view(["PATCH", "DELETE"])
def api_shelves_by_id(request: Request, id: str) -> Response:
    """PATCH: Rename a shelf, re-checking length and per-user uniqueness. Not-owned shelf returns 404. DELETE: Permanently delete a shelf and all its books (confirmation handled in the UI). Not-owned shelf returns 404."""
    user = _authenticated_user(request)
    if user is None:
        return _error_response(SESSION_INVALID)

    shelf = _get_owned_shelf(user, id)
    if shelf is None:
        return _error_response(SHELF_NOT_FOUND)

    if request.method == "DELETE":
        shelf.delete()
        return Response(status=204)

    serializer = ShelfRequest(data=request.data)
    if not serializer.is_valid():
        errors = serializer.errors
        if "name" in errors:
            codes = [getattr(detail, "code", None) for detail in errors["name"]]
            if "max_length" in codes:
                return _error_response(SHELF_NAME_TOO_LONG)
        return _error_response(SHELF_NAME_REQUIRED)
    name = serializer.validated_data["name"]
    if Shelf.objects.filter(user=user, name=name).exclude(pk=shelf.pk).exists():
        return _error_response(SHELF_NAME_TAKEN)

    shelf.name = name
    shelf.save(update_fields=["name"])
    return Response(_shelf_out(shelf), status=200)


@extend_schema(
    methods=["GET"], operation_id="get_api_shelves_by_id_books", responses=OpenApiTypes.OBJECT
)
@extend_schema(
    methods=["POST"],
    operation_id="post_api_shelves_by_id_books",
    request=OpenApiTypes.OBJECT,
    responses=OpenApiTypes.OBJECT,
)
@api_view(["GET", "POST"])
def api_shelves_by_id_books(request: Request, id: str) -> Response:
    """GET: List a shelf's books newest-first with title, author and read status. Not-owned shelf returns 404. POST: Add a book with required title and author, defaulting is_read false. Returns 'shelf is full' when at MAX_BOOKS_PER_SHELF."""
    user = _authenticated_user(request)
    if user is None:
        return _error_response(SESSION_INVALID)

    shelf = _get_owned_shelf(user, id)
    if shelf is None:
        return _error_response(SHELF_NOT_FOUND)

    if request.method == "GET":
        books = shelf.books.order_by("-created_at", "-id")
        return Response([_book_out(book) for book in books], status=200)

    serializer = BookRequest(data=request.data)
    if not serializer.is_valid():
        return _error_response(BOOK_FIELDS_REQUIRED)
    title = serializer.validated_data["title"]
    author = serializer.validated_data["author"]
    if not title or not author:
        return _error_response(BOOK_FIELDS_REQUIRED)

    if shelf.books.count() >= settings.MAX_BOOKS_PER_SHELF:
        return _error_response(SHELF_FULL)

    is_read = serializer.validated_data.get("is_read", False)
    book = Book.objects.create(shelf=shelf, title=title, author=author, is_read=is_read)
    return Response(_book_out(book), status=201)


@extend_schema(
    methods=["PATCH"],
    operation_id="patch_api_books_by_id",
    request=OpenApiTypes.OBJECT,
    responses=OpenApiTypes.OBJECT,
)
@extend_schema(
    methods=["DELETE"], operation_id="delete_api_books_by_id", responses=OpenApiTypes.OBJECT
)
@api_view(["PATCH", "DELETE"])
def api_books_by_id(request: Request, id: str) -> Response:
    """PATCH: Edit title/author (both required when present) and/or toggle is_read. Not-owned book returns 404. DELETE: Permanently delete a book (confirmation handled in the UI). Not-owned book returns 404."""
    user = _authenticated_user(request)
    if user is None:
        return _error_response(SESSION_INVALID)

    book = _get_owned_book(user, id)
    if book is None:
        return _error_response(BOOK_NOT_FOUND)

    if request.method == "DELETE":
        book.delete()
        return Response(status=204)

    serializer = BookPatchRequest(data=request.data)
    if not serializer.is_valid():
        return _error_response(BOOK_FIELDS_REQUIRED)
    data = serializer.validated_data
    has_title = "title" in data
    has_author = "author" in data
    if has_title != has_author:
        return _error_response(BOOK_FIELDS_REQUIRED)
    if has_title and (not data["title"] or not data["author"]):
        return _error_response(BOOK_FIELDS_REQUIRED)

    update_fields = []
    if has_title:
        book.title = data["title"]
        book.author = data["author"]
        update_fields += ["title", "author"]
    if "read" in data:
        book.is_read = data["read"]
        update_fields.append("is_read")
    if update_fields:
        book.save(update_fields=update_fields)

    return Response(_book_out(book), status=200)
