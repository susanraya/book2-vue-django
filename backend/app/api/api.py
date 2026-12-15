"""Views for API.

Endpoints the approved API spec declares without naming a component that owns them.

Every view is a stub returning a placeholder. The shape comes from the approved
API spec; the behaviour does not exist yet.
"""

import secrets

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
    TOKEN_REQUIRED,
)
from app.models import AuthToken, User
from app.serializers import (
    ErrorOut,
    SignInRequest,
    SignInResponse,
    SignOutRequest,
    SignOutResponse,
    SignupRequest,
    SignupResponse,
)
from app.stubs import not_implemented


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
    if not serializer.is_valid():
        return _error_response(TOKEN_REQUIRED)

    token = serializer.validated_data["token"]
    deleted, _ = AuthToken.objects.filter(key=token).delete()
    if deleted == 0:
        return _error_response(SESSION_INVALID)

    return Response(SignOutResponse({"signed_out": True}).data, status=200)


@extend_schema(methods=["GET"], operation_id="get_api_shelves", responses=OpenApiTypes.OBJECT)
@extend_schema(
    methods=["POST"],
    operation_id="post_api_shelves",
    request=OpenApiTypes.OBJECT,
    responses=OpenApiTypes.OBJECT,
)
@api_view(["GET", "POST"])
def api_shelves(request: Request) -> Response:
    """GET: List the signed-in user's shelves; empty list for a new user. POST: Create a shelf with a 1-100 character name unique to the user; duplicate returns 'name is taken'."""
    if _authenticated_user(request) is None:
        return _error_response(SESSION_INVALID)
    return Response(not_implemented(request, "/api/shelves"))


@extend_schema(
    methods=["PATCH"],
    operation_id="patch_api_shelves_by_id",
    request=OpenApiTypes.OBJECT,
    responses=OpenApiTypes.OBJECT,
)
@extend_schema(
    methods=["DELETE"], operation_id="delete_api_shelves_by_id", responses=OpenApiTypes.OBJECT
)
@api_view(["PATCH", "DELETE"])
def api_shelves_by_id(request: Request, id: str) -> Response:
    """PATCH: Rename a shelf, re-checking length and per-user uniqueness. Not-owned shelf returns 404. DELETE: Permanently delete a shelf and all its books (confirmation handled in the UI). Not-owned shelf returns 404."""
    if _authenticated_user(request) is None:
        return _error_response(SESSION_INVALID)
    return Response(not_implemented(request, "/api/shelves/{id}"))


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
    if _authenticated_user(request) is None:
        return _error_response(SESSION_INVALID)
    return Response(not_implemented(request, "/api/shelves/{id}/books"))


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
    if _authenticated_user(request) is None:
        return _error_response(SESSION_INVALID)
    return Response(not_implemented(request, "/api/books/{id}"))
