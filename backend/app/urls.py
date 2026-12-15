"""The application's URLs: one per path the approved API spec declares."""

from django.urls import path

from app.api.api import (
    api_auth_signin,
    api_auth_signout,
    api_auth_signup,
    api_books_by_id,
    api_shelves,
    api_shelves_by_id,
    api_shelves_by_id_books,
)

urlpatterns = [
    path("api/auth/signup", api_auth_signup),
    path("api/auth/signin", api_auth_signin),
    path("api/auth/signout", api_auth_signout),
    path("api/shelves", api_shelves),
    path("api/shelves/<str:id>", api_shelves_by_id),
    path("api/shelves/<str:id>/books", api_shelves_by_id_books),
    path("api/books/<str:id>", api_books_by_id),
]
