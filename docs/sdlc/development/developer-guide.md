# Developer Guide

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start status -->
_Up to date._
<!-- sdlc:auto:end status -->

<!-- sdlc:auto:start source -->
Generated from commit `183356e` · model `claude-sonnet-5`
<!-- sdlc:auto:end source -->

<!-- sdlc:auto:start overview -->
This repository holds two separately-generated apps for a personal bookshelf tool: a Vue 3 + Vite frontend (frontend/) built from an approved UI design and currently wired to its own seeded sample data, and a Django 5.1 + Django REST Framework backend (backend/) that implements signup/signin/signout, shelf CRUD, and book CRUD against PostgreSQL (SQLite as a local fallback). The backend uses DRF serializers for every request/response shape, drf-spectacular to publish an OpenAPI schema, and a simple bearer-token (AuthToken) scheme for sessions; the frontend talks to it (or to a deployed instance) through a generated openapi-fetch client.
<!-- sdlc:auto:end overview -->

<!-- sdlc:auto:start prerequisites -->
- Node.js (for npm, Vite, Vitest, Playwright)
- Python 3.12
- pip
- Docker and Docker Compose (for the PostgreSQL service)
<!-- sdlc:auto:end prerequisites -->

<!-- sdlc:auto:start setup -->
1. git clone the repository and cd into it
2. cd frontend && npm install
3. cd backend && pip install -r requirements.txt
4. cp .env.example .env   # DATABASE_URL points at the docker-compose db service
5. docker compose up -d db   # starts PostgreSQL on localhost:5432
6. cd backend && export $(cat ../.env \| xargs)
7. python manage.py migrate --run-syncdb   # creates users, shelves, books, auth_tokens tables
<!-- sdlc:auto:end setup -->

<!-- sdlc:auto:start run -->
| Name | Command | Description |
|---|---|---|
| backend dev server | `cd backend && python manage.py runserver` | Runs the Django/DRF API (health check at /health, app routes under /api). Falls back to SQLite (backend/app.db) if DATABASE_URL is unset. |
| frontend dev server | `cd frontend && npm run dev` | Starts the Vite dev server for the Vue 3 app. |
| frontend build | `cd frontend && npm run build` | Bundles the frontend app (no type-checking). |
| frontend preview | `cd frontend && npm run preview` | Serves the production build locally. |
| db service | `docker compose up -d db` | Starts the PostgreSQL 16 container used for durable persistence. |
| regenerate API client | `npm run gen:api` | Exports the backend's OpenAPI schema and regenerates frontend/src/api/schema.ts via openapi-typescript. |
<!-- sdlc:auto:end run -->

<!-- sdlc:auto:start structure -->
| Path | Purpose |
|---|---|
| `backend/` | Django REST Framework service: settings, URL routing, models, serializers, and API views. |
| `backend/app` | Application code: models (User, AuthToken, Shelf, Book), serializers, views (app/api/api.py), URLs, error definitions. |
| `backend/config` | Django project settings, root URL config (including /health), and WSGI entry point. |
| `backend/tests` | Pytest unit and integration tests for auth, persistence, and signup/signout flows. |
| `backend/scripts` | export_openapi.py script used to generate the OpenAPI schema consumed by the frontend. |
| `frontend/` | Vue 3 + Vite single-page app: approved UI screens, API client, build and test tooling. |
| `frontend/src` | App source: screens, shared libs (api, ui, icons, brand), generated API client/schema, entry point. |
| `frontend/e2e` | Playwright end-to-end specs and support helpers. |
| `frontend/coverage` | Vitest coverage output (json-summary) for the test dashboard. |
| `.devcontainer/` | VS Code devcontainer configuration for a consistent dev environment. |
| `.quorq/` | Quorq platform metadata (handoff and project-start records). |
| `docker-compose.yml` | Defines the local PostgreSQL 16 service used for persistence. |
| `.env.example` | Template environment file, including DATABASE_URL for the local db service. |
<!-- sdlc:auto:end structure -->

<!-- sdlc:auto:start conventions -->
- Backend views are plain DRF function-based views decorated with @api_view and documented with drf-spectacular's @extend_schema for OpenAPI generation.
- Every API error response follows the same ErrorOut shape ({code, message}), with per-case constants (e.g. SHELF_NOT_FOUND, SHELF_FULL) defined alongside the views.
- One serializer per request body and per response per endpoint (e.g. SignupRequest/SignupResponse, ShelfRequest/ShelfOut, BookRequest/BookOut).
- Authentication is a custom opaque bearer token (AuthToken model) resolved per-request via the Authorization header, not Django's built-in auth/session middleware.
- Ownership checks on shelves/books return 404 (not 403) when a resource exists but belongs to another user.
- No Django migrations are checked in; tables are created via `migrate --run-syncdb` directly from models.py.
- Frontend screens are one single-file component per approved screen under src/screens/, sharing a common UI/icon vocabulary (src/lib/ui.ts, src/lib/icons.ts) and brand tokens (src/lib/brand.ts, src/index.css).
- Frontend never calls fetch directly; all API calls go through the generated client in src/api/client.ts, regenerated via `npm run gen:api` from the backend's OpenAPI schema.
- Session token is stored in localStorage (src/lib/api.ts) and attached as a bearer; a 401 response globally clears it and redirects to /sign-in (see App.vue).
<!-- sdlc:auto:end conventions -->

<!-- sdlc:auto:start testing -->
| Name | Command | Description |
|---|---|---|
| backend unit/integration tests | `cd backend && pytest` | Runs pytest (via pytest-django) over backend/tests, writing a JUnit report to reports/junit/pytest.xml. |
| backend lint | `cd backend && ruff check .` | Lints the Python code per ruff.toml. |
| backend format | `cd backend && ruff format .` | Formats the Python code with ruff. |
| frontend unit tests | `cd frontend && npm run test` | Runs Vitest component tests (jsdom) located beside the components in src/, with v8 coverage. |
| frontend e2e tests | `cd frontend && npm run test:e2e` | Runs Playwright specs in e2e/; boots the backend and a production preview build locally unless E2E_BASE_URL is set. |
| frontend e2e browser install | `cd frontend && npm run test:e2e:install` | Installs the Chromium browser Playwright needs. |
| frontend lint | `cd frontend && npm run lint` | Runs ESLint over the app; this is the gate the platform enforces. |
| frontend typecheck | `cd frontend && npm run typecheck` | Runs vue-tsc --noEmit over the TypeScript surrounding the JS screens. |
| frontend format check | `cd frontend && npm run format:check` | Checks Prettier formatting without writing changes. |
<!-- sdlc:auto:end testing -->

<!-- sdlc:auto:start troubleshooting -->
| Problem | Solution |
|---|---|
| Backend can't connect to PostgreSQL / DATABASE_URL errors | Run `docker compose up -d db` first, then `cp .env.example .env` and export its variables before starting the backend. Without DATABASE_URL set at all, the backend falls back to a local SQLite file (backend/app.db). |
| Frontend requests fail or hit the wrong API | Set VITE_API_BASE_URL when building/running the frontend; it defaults to http://localhost:8000, so ensure the Django dev server is running on that port. |
| `pytest` run from backend/ can't import the project | Run it from the backend/ directory itself; pytest.ini sets pythonpath = . so imports resolve only when invoked from there. |
| Playwright e2e tests fail to start the backend | The webServer config expects a `.venv/bin/python` inside backend/; create a virtualenv there and install requirements.txt into it before running `npm run test:e2e`. |
| 401 responses unexpectedly log the user out mid-session | This is by design: App.vue clears the stored session token and redirects to /sign-in whenever any API call returns 401, which happens if the AuthToken was deleted (signed out) or never matched a user. |
<!-- sdlc:auto:end troubleshooting -->
