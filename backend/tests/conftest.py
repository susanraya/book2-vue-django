"""Test fixtures: every test may use the database, and each runs inside a transaction
that is rolled back at its end (pytest-django's `db` fixture), so no test sees the rows
another one made. A test needs no `@pytest.mark.django_db` of its own.
"""

import pytest


@pytest.fixture(autouse=True)
def _database(db: None) -> None:
    """Opens the test database to every test, rolled back after each one."""
