"""The application's URLs: one per path the approved API spec declares."""

from django.urls import path

from app.api.api import api_auth_signin, api_auth_signout, api_auth_signup

urlpatterns = [
    path("api/auth/signup", api_auth_signup),
    path("api/auth/signin", api_auth_signin),
    path("api/auth/signout", api_auth_signout),
]
