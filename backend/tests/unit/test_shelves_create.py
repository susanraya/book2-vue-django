"""Unit tests for POST /api/shelves: name validation and per-user uniqueness (US-005)."""

import secrets

import pytest
from rest_framework.test import APIRequestFactory

from app.api.api import api_shelves
from app.models import AuthToken, Shelf, User
from app.shelves.service import ShelfServiceError, create_shelf

factory = APIRequestFactory()


def _signed_in_request(user: User, path: str = "/api/shelves", data: dict | None = None):
    tok = AuthToken.objects.create(key=secrets.token_urlsafe(32), user=user)
    request = factory.post(path, data or {}, format="json")
    request.META["HTTP_AUTHORIZATION"] = f"Bearer {tok.key}"
    return request


@pytest.mark.django_db
def test_ac010_creates_a_shelf_with_a_unique_name() -> None:
    user = User.objects.create(email="alice@example.com", password_hash="x")

    request = _signed_in_request(user, data={"name": "Fantasy"})
    response = api_shelves(request)

    assert response.status_code == 201
    assert response.data["name"] == "Fantasy"
    assert response.data["book_count"] == 0
    assert Shelf.objects.filter(user=user, name="Fantasy").exists()


@pytest.mark.django_db
def test_ac010_created_shelf_appears_in_the_users_list() -> None:
    user = User.objects.create(email="alice@example.com", password_hash="x")
    create_shelf(user, {"name": "Fantasy"})
    tok = AuthToken.objects.create(key=secrets.token_urlsafe(32), user=user)

    get_request = factory.get("/api/shelves")
    get_request.META["HTTP_AUTHORIZATION"] = f"Bearer {tok.key}"
    response = api_shelves(get_request)

    assert response.status_code == 200
    assert [shelf["name"] for shelf in response.data] == ["Fantasy"]


@pytest.mark.django_db
def test_ac011_rejects_a_name_the_user_already_has() -> None:
    user = User.objects.create(email="alice@example.com", password_hash="x")
    create_shelf(user, {"name": "Mystery"})

    request = _signed_in_request(user, data={"name": "Mystery"})
    response = api_shelves(request)

    assert response.status_code == 409
    assert response.data["code"] == "shelf_name_taken"
    assert Shelf.objects.filter(user=user, name="Mystery").count() == 1


@pytest.mark.django_db
def test_ac011_same_name_is_allowed_for_a_different_user() -> None:
    alice = User.objects.create(email="alice@example.com", password_hash="x")
    bob = User.objects.create(email="bob@example.com", password_hash="x")
    create_shelf(alice, {"name": "Mystery"})

    shelf = create_shelf(bob, {"name": "Mystery"})

    assert shelf.user_id == bob.id
    assert Shelf.objects.filter(name="Mystery").count() == 2


@pytest.mark.django_db
def test_ac012_rejects_an_empty_name() -> None:
    user = User.objects.create(email="bob@example.com", password_hash="x")

    request = _signed_in_request(user, data={"name": ""})
    response = api_shelves(request)

    assert response.status_code == 400
    assert response.data["code"] == "shelf_name_required"
    assert not Shelf.objects.filter(user=user).exists()


@pytest.mark.django_db
def test_ac012_rejects_a_missing_name() -> None:
    user = User.objects.create(email="bob@example.com", password_hash="x")

    request = _signed_in_request(user, data={})
    response = api_shelves(request)

    assert response.status_code == 400
    assert response.data["code"] == "shelf_name_required"


@pytest.mark.django_db
def test_ac012_rejects_a_name_over_100_characters() -> None:
    user = User.objects.create(email="bob@example.com", password_hash="x")
    long_name = "A" * 101

    request = _signed_in_request(user, data={"name": long_name})
    response = api_shelves(request)

    assert response.status_code == 400
    assert response.data["code"] == "shelf_name_too_long"
    assert not Shelf.objects.filter(user=user).exists()


@pytest.mark.django_db
def test_ac012_accepts_a_name_of_exactly_100_characters() -> None:
    user = User.objects.create(email="bob@example.com", password_hash="x")
    name = "A" * 100

    shelf = create_shelf(user, {"name": name})

    assert shelf.name == name


def test_create_shelf_raises_shelf_service_error_for_a_blank_name() -> None:
    user = User(id=1, email="bob@example.com", password_hash="x")

    with pytest.raises(ShelfServiceError) as excinfo:
        create_shelf(user, {"name": ""})

    assert excinfo.value.error["code"] == "shelf_name_required"
