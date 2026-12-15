"""Integration tests for keeping email, payments and file uploads out of
scope (US-018).
"""

import secrets

import pytest

FORBIDDEN_FIELD_NAMES = (
    "card_number",
    "cover_image",
    "payment",
    "billing",
    "email_sent",
    "file",
    "upload",
    "image",
)


def _assert_no_forbidden_fields(book: dict) -> None:
    allowed_keys = {"id", "title", "author", "is_read"}
    for key in book:
        assert key in allowed_keys, f"unexpected field {key!r} in book response"
    for name in FORBIDDEN_FIELD_NAMES:
        assert name not in book


@pytest.mark.django_db
def test_tc038_book_creation_returns_only_title_author_and_read_status(client):
    """TC-038: book data returned by the API never includes payment, billing
    or file/image-upload fields.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "alice.scope@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "alice.scope@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    shelf_response = client.post(
        "/api/shelves",
        {"name": "Fantasy"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    book_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {"title": "Dune", "author": "Frank Herbert"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert book_response.status_code == 201
    book = book_response.json()
    assert book["title"] == "Dune"
    assert book["author"] == "Frank Herbert"
    assert "is_read" in book
    _assert_no_forbidden_fields(book)


@pytest.mark.django_db
def test_tc039_payment_and_cover_image_data_sent_to_book_endpoint_is_not_stored(
    client,
):
    """TC-039: payment or file data sent to the book endpoint has no effect
    and is never saved or returned.
    """
    pw = secrets.token_urlsafe(16)

    signup_response = client.post(
        "/api/auth/signup",
        {"email": "alice.scope@example.com", "password": pw},
        content_type="application/json",
    )
    assert signup_response.status_code == 201

    signin_response = client.post(
        "/api/auth/signin",
        {"email": "alice.scope@example.com", "password": pw},
        content_type="application/json",
    )
    assert signin_response.status_code == 200
    tok = signin_response.json()["token"]
    assert tok

    shelf_response = client.post(
        "/api/shelves",
        {"name": "Fantasy"},
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert shelf_response.status_code == 201
    shelf_id = shelf_response.json()["id"]

    book_response = client.post(
        f"/api/shelves/{shelf_id}/books",
        {
            "title": "Hyperion",
            "author": "Dan Simmons",
            "card_number": "4111111111111111",
            "cover_image": "cover.jpg",
        },
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert book_response.status_code == 201
    book = book_response.json()
    assert book["title"] == "Hyperion"
    assert book["author"] == "Dan Simmons"
    _assert_no_forbidden_fields(book)
    assert "4111111111111111" not in str(book)
    assert "cover.jpg" not in str(book)

    books_response = client.get(
        f"/api/shelves/{shelf_id}/books",
        HTTP_AUTHORIZATION=f"Bearer {tok}",
    )
    assert books_response.status_code == 200
    books = books_response.json()
    hyperion = next(b for b in books if b["title"] == "Hyperion")
    assert hyperion["author"] == "Dan Simmons"
    _assert_no_forbidden_fields(hyperion)
    assert "4111111111111111" not in str(books)
    assert "cover.jpg" not in str(books)


@pytest.mark.django_db
def test_tc042_no_payment_or_file_upload_endpoints_exist_at_the_api_level(client):
    """TC-042: plausible payment, billing and file/cover-image-upload routes
    are not implemented anywhere in the API.
    """
    payments_response = client.post(
        "/api/payments",
        {"amount": "10.00", "card_number": "4111111111111111"},
        content_type="application/json",
    )
    assert payments_response.status_code == 404

    billing_response = client.post(
        "/api/billing",
        {"plan": "premium"},
        content_type="application/json",
    )
    assert billing_response.status_code == 404

    upload_response = client.post(
        "/api/upload",
        {"file": "cover.jpg"},
        content_type="application/json",
    )
    assert upload_response.status_code == 404
