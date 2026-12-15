"""Integration tests for PATCH /api/shelves/{id} (US-007)."""

import secrets

import pytest


@pytest.mark.django_db
def test_tc043_rename_shelf_to_a_new_valid_unique_name(client):
    """TC-043: a shelf can be renamed to an unused 1-to-100 character name."""
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "maria@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "maria@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    create_response = client.post(
        "/api/shelves",
        {"name": "Fiction"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert create_response.status_code == 201
    shelf_id = create_response.json()["id"]

    rename_response = client.patch(
        f"/api/shelves/{shelf_id}",
        {"name": "Classics"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert rename_response.status_code == 200
    assert rename_response.json()["name"] == "Classics"

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelves_response.status_code == 200
    shelf_names = [s["name"] for s in shelves_response.json()]
    assert "Classics" in shelf_names
    assert "Fiction" not in shelf_names


@pytest.mark.django_db
def test_tc044_rename_a_shelf_not_owned_by_the_signed_in_user(client):
    """TC-044: renaming a shelf owned by another user returns 404 and makes
    no change.
    """
    alice_pw = secrets.token_urlsafe(16)
    alice_signup_response = client.post(
        "/api/auth/signup",
        {"email": "alice@example.com", "password": alice_pw},
        content_type="application/json",
    )
    assert alice_signup_response.status_code == 201

    alice_signin_response = client.post(
        "/api/auth/signin",
        {"email": "alice@example.com", "password": alice_pw},
        content_type="application/json",
    )
    assert alice_signin_response.status_code == 200
    alice_tok = alice_signin_response.json()["token"]
    assert alice_tok

    create_response = client.post(
        "/api/shelves",
        {"name": "Alice Shelf"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert create_response.status_code == 201
    shelf_id = create_response.json()["id"]

    signout_response = client.post(
        "/api/auth/signout",
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok}",
    )
    assert signout_response.status_code == 200

    bob_pw = secrets.token_urlsafe(16)
    bob_signup_response = client.post(
        "/api/auth/signup",
        {"email": "bob@example.com", "password": bob_pw},
        content_type="application/json",
    )
    assert bob_signup_response.status_code == 201

    bob_signin_response = client.post(
        "/api/auth/signin",
        {"email": "bob@example.com", "password": bob_pw},
        content_type="application/json",
    )
    assert bob_signin_response.status_code == 200
    bob_tok = bob_signin_response.json()["token"]
    assert bob_tok

    rename_response = client.patch(
        f"/api/shelves/{shelf_id}",
        {"name": "Hacked"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {bob_tok}",
    )
    assert rename_response.status_code == 404

    alice_signin_again_response = client.post(
        "/api/auth/signin",
        {"email": "alice@example.com", "password": alice_pw},
        content_type="application/json",
    )
    assert alice_signin_again_response.status_code == 200
    alice_tok_again = alice_signin_again_response.json()["token"]
    assert alice_tok_again

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {alice_tok_again}",
    )
    assert shelves_response.status_code == 200
    shelf_names = [s["name"] for s in shelves_response.json()]
    assert "Alice Shelf" in shelf_names
    assert "Hacked" not in shelf_names


@pytest.mark.django_db
def test_tc046_rename_shelf_to_a_name_already_used_by_another_of_my_shelves(client):
    """TC-046: renaming to a name matching another owned shelf is rejected
    with 'name is taken'.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "maria2@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "maria2@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    fiction_response = client.post(
        "/api/shelves",
        {"name": "Fiction"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert fiction_response.status_code == 201
    fiction_id = fiction_response.json()["id"]

    nonfiction_response = client.post(
        "/api/shelves",
        {"name": "Non-fiction"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert nonfiction_response.status_code == 201

    rename_response = client.patch(
        f"/api/shelves/{fiction_id}",
        {"name": "Non-fiction"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert rename_response.status_code == 409
    assert rename_response.json()["message"] == "name is taken"

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelves_response.status_code == 200
    shelf_names = [s["name"] for s in shelves_response.json()]
    assert "Fiction" in shelf_names
    assert "Non-fiction" in shelf_names


@pytest.mark.django_db
def test_tc048_rename_shelf_to_an_empty_name(client):
    """TC-048: renaming a shelf to an empty name is rejected and the user is
    told the name is required.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "maria3@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "maria3@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    create_response = client.post(
        "/api/shelves",
        {"name": "Fiction"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert create_response.status_code == 201
    shelf_id = create_response.json()["id"]

    rename_response = client.patch(
        f"/api/shelves/{shelf_id}",
        {"name": ""},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert rename_response.status_code == 400
    assert "required" in rename_response.json()["message"].lower()

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelves_response.status_code == 200
    shelf_names = [s["name"] for s in shelves_response.json()]
    assert "Fiction" in shelf_names


@pytest.mark.django_db
def test_tc049_rename_shelf_to_a_name_longer_than_100_characters(client):
    """TC-049: renaming a shelf to a name over 100 characters is rejected
    and the user is told the maximum length.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "maria4@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "maria4@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    create_response = client.post(
        "/api/shelves",
        {"name": "Fiction"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert create_response.status_code == 201
    shelf_id = create_response.json()["id"]

    too_long_name = "A" * 101
    rename_response = client.patch(
        f"/api/shelves/{shelf_id}",
        {"name": too_long_name},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert rename_response.status_code == 400
    assert "100" in rename_response.json()["message"]

    shelves_response = client.get(
        "/api/shelves",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelves_response.status_code == 200
    shelf_names = [s["name"] for s in shelves_response.json()]
    assert "Fiction" in shelf_names
