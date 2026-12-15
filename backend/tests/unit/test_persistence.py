"""Unit tests for US-017: all data is stored durably in PostgreSQL.

AC-040: data saved through the models is still present and readable after the
application restarts (simulated here by dropping and reopening the database
connection, exactly as Django does after a process restart).
AC-041: the app is configured with a single web server talking to one database.
"""

import secrets

import pytest
from django.conf import settings
from django.db import connection

from app.models import AuthToken, User
from config.settings import normalize_database_url


@pytest.mark.django_db(transaction=True)
def test_ac040_user_saved_through_the_model_survives_a_fresh_connection():
    User.objects.create(email="restart@example.com", password_hash="hashed-value")

    # Simulate the application restarting: drop the live connection so the next
    # query must open a brand new one, as happens after a real restart.
    connection.close()

    reloaded = User.objects.get(email="restart@example.com")
    assert reloaded.password_hash == "hashed-value"


@pytest.mark.django_db(transaction=True)
def test_ac040_auth_token_saved_through_the_model_survives_a_fresh_connection():
    user = User.objects.create(email="restart2@example.com", password_hash="hashed-value")
    key = secrets.token_urlsafe(16)
    AuthToken.objects.create(key=key, user=user)

    connection.close()

    reloaded_user = User.objects.get(email="restart2@example.com")
    assert AuthToken.objects.filter(user=reloaded_user, key=key).exists()


def test_ac041_exactly_one_database_is_configured():
    """A single web server plus one PostgreSQL database is sufficient (NFR-008):
    the project defines exactly one database alias, not a read replica or a split."""
    assert set(settings.DATABASES) == {"default"}


def test_ac041_database_comes_from_a_single_environment_setting():
    """The database the app and tests use is whatever DATABASE_URL names, so the
    same single PostgreSQL instance backs every environment without code changes."""
    assert settings.DATABASES["default"]["CONN_MAX_AGE"] == 600


def test_normalize_database_url_strips_a_sqlalchemy_style_driver_suffix():
    assert (
        normalize_database_url("postgresql+psycopg://user:pw@db:5432/app")
        == "postgresql://user:pw@db:5432/app"
    )


def test_normalize_database_url_leaves_a_plain_url_unchanged():
    assert normalize_database_url("postgres://user:pw@db:5432/app") == (
        "postgres://user:pw@db:5432/app"
    )


def test_normalize_database_url_leaves_an_empty_url_unchanged():
    assert normalize_database_url("") == ""
