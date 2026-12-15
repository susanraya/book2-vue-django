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


class Shelf(models.Model):
    """A shelf created by its owner through POST /api/shelves.

    The name is unique per user (not globally): two different users may each have a
    shelf named "Fiction".
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="shelves")
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "app"
        constraints = [
            models.UniqueConstraint(fields=["user", "name"], name="unique_shelf_name_per_user")
        ]

    def __str__(self) -> str:
        return self.name


class Book(models.Model):
    """A book on a shelf, added through POST /api/shelves/{id}/books."""

    shelf = models.ForeignKey(Shelf, on_delete=models.CASCADE, related_name="books")
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "app"

    def __str__(self) -> str:
        return self.title
