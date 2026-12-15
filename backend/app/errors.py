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
