"""Views for API.

Endpoints the approved API spec declares without naming a component that owns them.

Every view is a stub returning a placeholder. The shape comes from the approved
API spec; the behaviour does not exist yet.
"""

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view
from rest_framework.request import Request
from rest_framework.response import Response

from app.stubs import not_implemented


@extend_schema(
    methods=["POST"],
    operation_id="post_api_auth_signup",
    request=OpenApiTypes.OBJECT,
    responses=OpenApiTypes.OBJECT,
)
@api_view(["POST"])
def api_auth_signup(request: Request) -> Response:
    """POST: Create an account with email and password; rejects duplicate email, missing fields or malformed email. Password stored only as a hash."""
    return Response(not_implemented(request, "/api/auth/signup"))


@extend_schema(
    methods=["POST"],
    operation_id="post_api_auth_signin",
    request=OpenApiTypes.OBJECT,
    responses=OpenApiTypes.OBJECT,
)
@api_view(["POST"])
def api_auth_signin(request: Request) -> Response:
    """POST: Verify credentials and start a session; returns an opaque token in the body. Wrong email or password returns a single generic message."""
    return Response(not_implemented(request, "/api/auth/signin"))


@extend_schema(
    methods=["POST"],
    operation_id="post_api_auth_signout",
    request=OpenApiTypes.OBJECT,
    responses=OpenApiTypes.OBJECT,
)
@api_view(["POST"])
def api_auth_signout(request: Request) -> Response:
    """POST: End the current session by revoking the opaque token on the server."""
    return Response(not_implemented(request, "/api/auth/signout"))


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
    return Response(not_implemented(request, "/api/books/{id}"))
