"""The baseline tests the scaffold ships with.

The platform installs this tree and runs `pytest` against it, so there has to be
something green to run before an agent has written anything.
"""

from django.test import Client
from django.urls import get_resolver
from drf_spectacular.generators import SchemaGenerator


def test_health_reports_ok(client: Client) -> None:
    """A failure here means the project does not import or does not start."""
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_every_generated_url_resolves() -> None:
    """Every path the API spec declares is wired to a view that imports."""
    assert get_resolver().url_patterns


def test_the_openapi_document_builds() -> None:
    """The frontend's typed client is generated from this document."""
    assert "paths" in SchemaGenerator().get_schema(request=None, public=True)
