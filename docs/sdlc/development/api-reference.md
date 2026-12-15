# API Reference

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start endpoints -->
| Method | Path | Handler | Source | Summary |
|---|---|---|---|---|
| GET | /api/auth/signin | api_auth_signin | `backend/app/urls.py` | — |
| GET | /api/auth/signout | api_auth_signout | `backend/app/urls.py` | — |
| GET | /api/auth/signup | api_auth_signup | `backend/app/urls.py` | — |
| GET | /api/books/{id} | api_books_by_id | `backend/app/urls.py` | — |
| GET | /api/shelves | api_shelves | `backend/app/urls.py` | — |
| GET | /api/shelves/{id} | api_shelves_by_id | `backend/app/urls.py` | — |
| GET | /api/shelves/{id}/books | api_shelves_by_id_books | `backend/app/urls.py` | — |
| GET | /health | health | `backend/config/urls.py` | — |
<!-- sdlc:auto:end endpoints -->

<!-- sdlc:auto:start drift -->
**Designed but missing:**

- DELETE /api/books/{id}
- DELETE /api/shelves/{id}
- PATCH /api/books/{id}
- PATCH /api/shelves/{id}
- POST /api/auth/signin
- POST /api/auth/signout
- POST /api/auth/signup
- POST /api/shelves
- POST /api/shelves/{id}/books

**Code only:**

- GET /api/auth/signin
- GET /api/auth/signout
- GET /api/auth/signup
- GET /api/books/{id}
- GET /api/shelves/{id}
<!-- sdlc:auto:end drift -->

<!-- sdlc:auto:start source -->
Generated from commit `a99383b`
<!-- sdlc:auto:end source -->
