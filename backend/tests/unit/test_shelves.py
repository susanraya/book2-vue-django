"""Unit tests for GET /api/shelves: listing the signed-in user's shelves (US-006)."""

import secrets

import pytest
from rest_framework.test import APIRequestFactory

from app.api.api import api_shelves
from app.models import AuthToken, User
from app.shelves.service import create_shelf

factory = APIRequestFactory()


def _signed_in_get(user: User):
    tok = AuthToken.objects.create(key=secrets.token_urlsafe(32), user=user)
    request = factory.get("/api/shelves")
    request.META["HTTP_AUTHORIZATION"] = f"Bearer {tok.key}"
    return request


@pytest.mark.django_db
def test_ac013_lists_the_signed_in_users_shelves() -> None:
    user = User.objects.create(email="mia@example.com", password_hash="x")
    create_shelf(user, {"name": "Fantasy"})
    create_shelf(user, {"name": "Sci-Fi"})

    response = api_shelves(_signed_in_get(user))

    assert response.status_code == 200
    names = [shelf["name"] for shelf in response.data]
    assert names == ["Fantasy", "Sci-Fi"]


@pytest.mark.django_db
def test_ac013_only_lists_shelves_owned_by_the_signed_in_user() -> None:
    mia = User.objects.create(email="mia@example.com", password_hash="x")
    liam = User.objects.create(email="liam@example.com", password_hash="x")
    create_shelf(mia, {"name": "Fantasy"})
    create_shelf(liam, {"name": "Comics"})

    response = api_shelves(_signed_in_get(mia))

    assert response.status_code == 200
    names = [shelf["name"] for shelf in response.data]
    assert names == ["Fantasy"]


@pytest.mark.django_db
def test_ac013_each_shelf_includes_an_id_to_open_it() -> None:
    user = User.objects.create(email="mia@example.com", password_hash="x")
    shelf = create_shelf(user, {"name": "Fantasy"})

    response = api_shelves(_signed_in_get(user))

    assert response.status_code == 200
    assert response.data[0]["id"] == shelf.id


@pytest.mark.django_db
def test_ac014_returns_an_empty_list_for_a_user_with_no_shelves() -> None:
    user = User.objects.create(email="noah@example.com", password_hash="x")

    response = api_shelves(_signed_in_get(user))

    assert response.status_code == 200
    assert response.data == []


@pytest.mark.django_db
def test_ac013_rejects_a_request_without_a_session() -> None:
    request = factory.get("/api/shelves")

    response = api_shelves(request)

    assert response.status_code == 401
    assert response.data["code"] == "session_invalid"
