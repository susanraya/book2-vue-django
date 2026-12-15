"""Error codes the API returns, one constant per error.

Each constant is a dict with the HTTP status, the machine-readable code, and a
short, user-facing message. Views built on top of these stubs return the
matching ErrorOut body with this status.
"""

EMAIL_ALREADY_REGISTERED = {
    "status": 409,
    "code": "email_already_registered",
    "message": "This email is already registered.",
}

EMAIL_REQUIRED = {
    "status": 400,
    "code": "email_required",
    "message": "Email is required.",
}

EMAIL_INVALID = {
    "status": 400,
    "code": "email_invalid",
    "message": "Enter a valid email address.",
}

PASSWORD_REQUIRED = {
    "status": 400,
    "code": "password_required",
    "message": "Password is required.",
}

INVALID_CREDENTIALS = {
    "status": 401,
    "code": "invalid_credentials",
    "message": "Incorrect email or password.",
}

TOKEN_REQUIRED = {
    "status": 400,
    "code": "token_required",
    "message": "A session token is required.",
}

SESSION_INVALID = {
    "status": 401,
    "code": "session_invalid",
    "message": "Your session has ended. Please sign in again.",
}

SHELF_NAME_REQUIRED = {
    "status": 400,
    "code": "shelf_name_required",
    "message": "Name is required.",
}

SHELF_NAME_TOO_LONG = {
    "status": 400,
    "code": "shelf_name_too_long",
    "message": "Name must be at most 100 characters.",
}

SHELF_NAME_TAKEN = {
    "status": 409,
    "code": "shelf_name_taken",
    "message": "name is taken",
}

SHELF_NOT_FOUND = {
    "status": 404,
    "code": "shelf_not_found",
    "message": "Shelf not found.",
}

BOOK_FIELDS_REQUIRED = {
    "status": 400,
    "code": "book_fields_invalid",
    "message": "Title and author are required.",
}

SHELF_FULL = {
    "status": 409,
    "code": "shelf_full",
    "message": "This shelf is full.",
}

BOOK_NOT_FOUND = {
    "status": 404,
    "code": "book_not_found",
    "message": "Book not found.",
}
