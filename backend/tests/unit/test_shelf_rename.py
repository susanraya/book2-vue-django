"""Unit tests for PATCH /api/shelves/{id}: renaming a shelf (US-007)."""

import secrets

import pytest
from rest_framework.test import APIRequestFactory

from app.api.api import api_shelves_by_id
from app.models import AuthToken, Shelf, User

factory = APIRequestFactory()


def _signed_in_patch(user: User, shelf_id: int, data: dict):
    tok = AuthToken.objects.create(key=secrets.token_urlsafe(32), user=user)
    request = factory.patch(f"/api/shelves/{shelf_id}", data, format="json")
    request.META["HTTP_AUTHORIZATION"] = f"Bearer {tok.key}"
    return request


@pytest.mark.django_db
def test_ac015_renames_a_shelf_to_a_new_unique_name() -> None:
    user = User.objects.create(email="maria@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Fiction")

    request = _signed_in_patch(user, shelf.id, {"name": "Classics"})
    response = api_shelves_by_id(request, str(shelf.id))

    assert response.status_code == 200
    assert response.data["name"] == "Classics"
    shelf.refresh_from_db()
    assert shelf.name == "Classics"


@pytest.mark.django_db
def test_ac015_accepts_a_name_of_exactly_100_characters() -> None:
    user = User.objects.create(email="maria@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Fiction")
    name = "A" * 100

    request = _signed_in_patch(user, shelf.id, {"name": name})
    response = api_shelves_by_id(request, str(shelf.id))

    assert response.status_code == 200
    shelf.refresh_from_db()
    assert shelf.name == name


@pytest.mark.django_db
def test_ac015_rejects_a_not_owned_shelf_with_404() -> None:
    owner = User.objects.create(email="alice@example.com", password_hash="x")
    other = User.objects.create(email="bob@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=owner, name="Alice Shelf")

    request = _signed_in_patch(other, shelf.id, {"name": "Hacked"})
    response = api_shelves_by_id(request, str(shelf.id))

    assert response.status_code == 404
    assert response.data["code"] == "shelf_not_found"
    shelf.refresh_from_db()
    assert shelf.name == "Alice Shelf"


@pytest.mark.django_db
def test_ac034_renaming_a_not_owned_shelf_reveals_no_detail_about_it() -> None:
    owner = User.objects.create(email="bob@example.com", password_hash="x")
    other = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=owner, name="Sci-Fi Reads")

    request = _signed_in_patch(other, shelf.id, {"name": "Hacked Shelf"})
    response = api_shelves_by_id(request, str(shelf.id))

    assert response.status_code == 404
    assert set(response.data.keys()) == {"code", "message"}
    assert "Sci-Fi Reads" not in str(response.data)


@pytest.mark.django_db
def test_ac035_renaming_a_not_owned_shelf_leaves_the_owners_shelf_unchanged() -> None:
    owner = User.objects.create(email="bob@example.com", password_hash="x")
    other = User.objects.create(email="alice@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=owner, name="Sci-Fi Reads")

    request = _signed_in_patch(other, shelf.id, {"name": "Hacked Shelf"})
    api_shelves_by_id(request, str(shelf.id))

    owner_shelves = api_shelves_by_id(
        _signed_in_patch(owner, shelf.id, {"name": "Sci-Fi Reads"}), str(shelf.id)
    )
    assert owner_shelves.status_code == 200
    shelf.refresh_from_db()
    assert shelf.name == "Sci-Fi Reads"


@pytest.mark.django_db
def test_ac016_rejects_a_name_matching_another_of_the_users_shelves() -> None:
    user = User.objects.create(email="maria@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Fiction")
    Shelf.objects.create(user=user, name="Non-fiction")

    request = _signed_in_patch(user, shelf.id, {"name": "Non-fiction"})
    response = api_shelves_by_id(request, str(shelf.id))

    assert response.status_code == 409
    assert response.data["code"] == "shelf_name_taken"
    shelf.refresh_from_db()
    assert shelf.name == "Fiction"


@pytest.mark.django_db
def test_ac016_renaming_to_its_own_current_name_is_allowed() -> None:
    user = User.objects.create(email="maria@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Fiction")

    request = _signed_in_patch(user, shelf.id, {"name": "Fiction"})
    response = api_shelves_by_id(request, str(shelf.id))

    assert response.status_code == 200
    assert response.data["name"] == "Fiction"


@pytest.mark.django_db
def test_ac017_rejects_an_empty_name() -> None:
    user = User.objects.create(email="maria@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Fiction")

    request = _signed_in_patch(user, shelf.id, {"name": ""})
    response = api_shelves_by_id(request, str(shelf.id))

    assert response.status_code == 400
    assert response.data["code"] == "shelf_name_required"
    shelf.refresh_from_db()
    assert shelf.name == "Fiction"


@pytest.mark.django_db
def test_ac017_rejects_a_missing_name() -> None:
    user = User.objects.create(email="maria@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Fiction")

    request = _signed_in_patch(user, shelf.id, {})
    response = api_shelves_by_id(request, str(shelf.id))

    assert response.status_code == 400
    assert response.data["code"] == "shelf_name_required"


@pytest.mark.django_db
def test_ac017_rejects_a_name_over_100_characters() -> None:
    user = User.objects.create(email="maria@example.com", password_hash="x")
    shelf = Shelf.objects.create(user=user, name="Fiction")
    long_name = "A" * 101

    request = _signed_in_patch(user, shelf.id, {"name": long_name})
    response = api_shelves_by_id(request, str(shelf.id))

    assert response.status_code == 400
    assert response.data["code"] == "shelf_name_too_long"
    shelf.refresh_from_db()
    assert shelf.name == "Fiction"
