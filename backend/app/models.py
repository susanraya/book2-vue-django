"""Django models.

`manage.py migrate --run-syncdb` creates their tables; there are no migrations.
"""

from django.db import models


class User(models.Model):
    """An account created through POST /api/auth/signup.

    The password is never stored in plain text: only its hash (NFR-001).
    """

    email = models.EmailField(unique=True)
    password_hash = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "app"

    def __str__(self) -> str:
        return self.email


class AuthToken(models.Model):
    """An authenticated session started by POST /api/auth/signin.

    The `key` is the opaque token returned to the client; it identifies the session.
    """

    key = models.CharField(max_length=64, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="auth_tokens")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "app"

    def __str__(self) -> str:
        return self.key
