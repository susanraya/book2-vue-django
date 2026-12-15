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
