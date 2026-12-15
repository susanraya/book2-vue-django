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
