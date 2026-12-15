"""DRF serializers, one per request body and response the API spec declares."""

from rest_framework import serializers


class ErrorOut(serializers.Serializer):
    """The shape of every error response, whatever the endpoint."""

    code = serializers.CharField()
    message = serializers.CharField()


class SignupRequest(serializers.Serializer):
    """POST /api/auth/signup request body."""

    email = serializers.EmailField()
    password = serializers.CharField()


class SignupResponse(serializers.Serializer):
    """POST /api/auth/signup 201 response: the account that was created."""

    email = serializers.EmailField()


class SignInRequest(serializers.Serializer):
    """POST /api/auth/signin request body."""

    email = serializers.EmailField()
    password = serializers.CharField()


class SignInResponse(serializers.Serializer):
    """POST /api/auth/signin 200 response: the opaque session token."""

    token = serializers.CharField()


class SignOutRequest(serializers.Serializer):
    """POST /api/auth/signout request body: the session token to revoke."""

    token = serializers.CharField()


class SignOutResponse(serializers.Serializer):
    """POST /api/auth/signout 200 response: confirms the session has ended."""

    signed_out = serializers.BooleanField()


class ShelfRequest(serializers.Serializer):
    """POST/PATCH /api/shelves request body: the shelf's name."""

    name = serializers.CharField(max_length=100)


class ShelfOut(serializers.Serializer):
    """A shelf as returned by the shelves endpoints."""

    id = serializers.IntegerField()
    name = serializers.CharField()
    book_count = serializers.IntegerField()


class BookRequest(serializers.Serializer):
    """POST /api/shelves/{id}/books request body."""

    title = serializers.CharField()
    author = serializers.CharField()
    is_read = serializers.BooleanField(required=False, default=False)


class BookOut(serializers.Serializer):
    """A book as returned by the books endpoints."""

    id = serializers.IntegerField()
    title = serializers.CharField()
    author = serializers.CharField()
    is_read = serializers.BooleanField()


class BookPatchRequest(serializers.Serializer):
    """PATCH /api/books/{id} request body: all fields optional."""

    title = serializers.CharField(required=False)
    author = serializers.CharField(required=False)
    is_read = serializers.BooleanField(required=False)


class BookDeleteResponse(serializers.Serializer):
    """DELETE /api/books/{id} 200 response: confirms the book was permanently removed."""

    deleted = serializers.BooleanField()
