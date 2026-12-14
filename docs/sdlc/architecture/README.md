# Architecture

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
## Overview

### ARCH-OVERVIEW · approved · source: architecture:summary

Overall architecture for the personal bookshelf app, approved as version 1.

Vue 3 SPA (desktop/mobile) + Django 5.1 REST API + single PostgreSQL 16 database, deployed on AWS as one small EC2 web server plus managed RDS Postgres. Users sign up/sign in with email+password (hashed), create per-user-unique-named shelves (<=100 chars), add books with required title/author, view books newest-first, toggle read status, edit/delete, all strictly scoped to the owner. Capacity is governed by one app-wide MAX_BOOKS_PER_SHELF setting (default 50). Because SPA and API are on different origins, sign-in uses a server-side session keyed by an opaque Bearer token returned in the login response body (not a cookie), revoked on sign-out.

### ARCH-COMP-SPA · approved · source: architecture:component:spa

Vue 3 single-page frontend for desktop and mobile.

Responsive SPA providing sign-in/sign-up, shelves list, shelf detail with books, create/rename/delete shelf, add/edit/delete book, and read-status toggle. Holds the opaque session token client-side and sends it as `Authorization: Bearer` on every API call. Signed-out visitors can reach only the sign-in/sign-up view.

**Related:** ARCH-COMP-API

### ARCH-COMP-API · approved · source: architecture:component:api

Django REST API serving all application endpoints.

Handles authentication (signup/signin/signout), shelf CRUD with per-user unique names, book CRUD with capacity enforcement, read-status toggle, and strict ownership isolation (other users' data returned as not found). Hashes passwords and validates the opaque session token on every protected request.

**Related:** ARCH-COMP-SPA, ARCH-COMP-DB

### ARCH-COMP-DB · approved · source: architecture:component:db

PostgreSQL 16 database for durable storage.

Stores users, session tokens, shelves and books. Enforces the per-user unique shelf-name constraint and cascades book deletion when a shelf is removed (ON DELETE CASCADE).

**Related:** ARCH-COMP-API

### ARCH-PATH-AUTH · approved · source: architecture:critical_path:sign_up_and_sign_in

Sign-up and sign-in flow with hashed passwords and opaque session tokens.

A visitor submits email and password to create an account; the password is stored only as a hash. Sign-in verifies credentials and issues an opaque session token returned in the response body. Wrong email or password yields a single generic message that does not reveal whether the email exists.

**Related:** ARCH-COMP-API, ARCH-COMP-DB

### ARCH-PATH-CAPACITY · approved · source: architecture:critical_path:add_book_with_capacity_check

Adding a book enforces ownership and the per-shelf capacity limit.

A signed-in owner adds a book to their shelf. The API confirms the shelf belongs to the caller, requires non-empty title and author, and refuses the add when the shelf already holds MAX_BOOKS_PER_SHELF books (default 50, an app-wide setting).

**Related:** ARCH-COMP-API, ARCH-COMP-DB

### ARCH-PATH-ISOLATION · approved · source: architecture:critical_path:ownership_isolation

All shelf/book requests are scoped to the authenticated owner.

Every shelf and book request is filtered by the authenticated user. A shelf or book owned by someone else is reported as not found by any identifier, revealing nothing about its existence.

**Related:** ARCH-COMP-API, ARCH-COMP-DB

### ARCH-DATA-MODEL · approved · source: architecture:entities

Four-table data model: users, auth_tokens, shelves, books.

users(id, email, password_hash, created_at); auth_tokens(id, key, user_id, created_at); shelves(id, user_id, name, created_at); books(id, shelf_id, title, author, is_read, created_at). Per-user unique shelf name is a DB-level constraint; book deletion cascades from shelf deletion.

**Related:** ARCH-COMP-DB

### ARCH-API-AUTH · approved · source: architecture:endpoints:auth

Authentication endpoints: signup, signin, signout.

POST /api/auth/signup - creates an account with email/password; rejects duplicate email, missing fields, or malformed email; password stored only as a hash. POST /api/auth/signin - verifies credentials and starts a session, returning an opaque token in the body; wrong email or password returns one generic message. POST /api/auth/signout - ends the current session by revoking the opaque token server-side.

**Related:** ARCH-PATH-AUTH, ARCH-COMP-API

### ARCH-API-SHELVES · approved · source: architecture:endpoints:shelves

Shelf endpoints: list, create, rename, delete, list books.

GET /api/shelves - lists the signed-in user's shelves (empty list for a new user). POST /api/shelves - creates a shelf with a 1-100 character name unique to the user; duplicate returns 'name is taken'. PATCH /api/shelves/{id} - renames a shelf, re-checking length and per-user uniqueness; not-owned shelf returns 404. DELETE /api/shelves/{id} - permanently deletes a shelf and its books (UI handles confirmation); not-owned shelf returns 404. GET /api/shelves/{id}/books - lists a shelf's books newest-first with title, author, read status; not-owned shelf returns 404.

**Related:** ARCH-PATH-ISOLATION, ARCH-COMP-API

### ARCH-API-BOOKS · approved · source: architecture:endpoints:books

Book endpoints: add, edit/toggle, delete.

POST /api/shelves/{id}/books - adds a book with required title and author, defaulting is_read to false; returns 'shelf is full' at MAX_BOOKS_PER_SHELF. PATCH /api/books/{id} - edits title/author (both required when present) and/or toggles is_read; not-owned book returns 404. DELETE /api/books/{id} - permanently deletes a book (UI handles confirmation); not-owned book returns 404.

**Related:** ARCH-PATH-CAPACITY, ARCH-PATH-ISOLATION, ARCH-COMP-API

### ARCH-DEPLOY-TOPOLOGY · approved · source: architecture:deployment_nodes

AWS deployment topology: static SPA hosting, single EC2 API server, managed RDS database.

Vue SPA built assets served from S3 behind CloudFront (static site hosting). Django API runs on gunicorn on a small EC2 instance (web server). PostgreSQL 16 runs on Amazon RDS (managed database).

**Related:** ARCH-COMP-SPA, ARCH-COMP-API, ARCH-COMP-DB

### ARCH-TECH-FRONTEND · approved · source: architecture:technology_decision:frontend

Vue 3 chosen as the frontend framework over React and Svelte.

Approved stack. Built as a responsive SPA for desktop and mobile, holding the opaque session token and sending it as Authorization: Bearer; served as static assets from a separate origin to the API.

**Related:** ARCH-COMP-SPA

### ARCH-TECH-BACKEND · approved · source: architecture:technology_decision:backend

Django 5.1 chosen as the backend framework over FastAPI and Express.

Approved stack. Provides authentication with hashed passwords, the ORM for shelves and books, and request handling; Django REST Framework (already in the scaffold) supplies REST endpoints and token authentication for the opaque session.

**Related:** ARCH-COMP-API

### ARCH-TECH-DATABASE · approved · source: architecture:technology_decision:database

PostgreSQL 16 chosen as the database over MySQL and SQLite.

Approved stack. A unique constraint on (user, name) enforces the per-user 'name is taken' rule, and ON DELETE CASCADE removes a shelf's books atomically, keeping data correct under concurrent requests.

**Related:** ARCH-COMP-DB

### ARCH-TECH-CLOUD · approved · source: architecture:technology_decision:cloud

AWS chosen as the cloud provider over Fly.io and Render.

Approved stack. A small EC2 instance runs the Django API, S3+CloudFront serve the Vue SPA, and managed RDS runs PostgreSQL 16 cheaply at this scale.

**Related:** ARCH-DEPLOY-TOPOLOGY
<!-- sdlc:auto:end narrative -->

<!-- sdlc:auto:start building-blocks -->
## Building Block View

| ID | Name | Technology | Responsibility | Depends on |
|---|---|---|---|---|
| spa | Vue 3 Web Frontend | Vue 3 | Responsive SPA for desktop and mobile: sign-in/sign-up views, shelves list, shelf detail with books, create/rename/delete shelf, add/edit/delete book and toggle read. Stores the opaque session token and sends it as Authorization: Bearer on every API call. Signed-out visitors reach only the sign-in/sign-up view. | api |
| api | Django REST API | Django 5.1 | Serves all application endpoints: authentication (signup, signin, signout), shelf CRUD with per-user unique names, book CRUD with capacity enforcement, read-status toggle and strict ownership isolation (others' data reported as not found). Hashes passwords and validates the opaque session token on every protected request. | db |
| db | PostgreSQL Database | PostgreSQL 16 | Durable storage for users, session tokens, shelves and books. Enforces the per-user unique shelf-name constraint and cascades book deletion when a shelf is removed. | — |

```mermaid
graph TD
  c_spa["Vue 3 Web Frontend"]
  c_api["Django REST API"]
  c_db["PostgreSQL Database"]
  c_spa --> c_api
  c_api --> c_db
```
<!-- sdlc:auto:end building-blocks -->

<!-- sdlc:auto:start runtime -->
## Runtime View

### Sign up and sign in

A visitor submits email and password to create an account (password stored only as a hash). Sign-in verifies credentials and issues an opaque session token returned in the response body; wrong email or password yields a single generic message that does not reveal whether the email exists.

- **Components:** spa, api, db
- **Modules:** accounts.views, accounts.serializers, accounts.auth
- **Key functions:** signup(email, password), signin(email, password), issue_token(user), signout(token)

```mermaid
sequenceDiagram
  participant U as Vue SPA
  participant A as Django API
  participant D as PostgreSQL
  U->>A: POST /api/auth/signin email and password
  A->>D: SELECT user by email
  D-->>A: user row or none
  A->>A: verify password hash
  alt valid
    A->>D: INSERT auth token for user
    A-->>U: 200 token in body
  else invalid
    A-->>U: 401 generic invalid credentials
  end
```

### Add a book with capacity check

A signed-in owner adds a book to their shelf. The API confirms the shelf belongs to the caller, requires non-empty title and author, and refuses when the shelf already holds MAX_BOOKS_PER_SHELF books.

- **Components:** spa, api, db
- **Modules:** books.views, books.serializers, shelves.permissions
- **Key functions:** add_book(shelf_id, title, author), assert_owner(user, shelf_id), count_books(shelf_id)

```mermaid
sequenceDiagram
  participant U as Vue SPA
  participant A as Django API
  participant D as PostgreSQL
  U->>A: POST /api/shelves/42/books Bearer token
  A->>D: SELECT shelf 42 where owner is user
  D-->>A: shelf or none
  alt not owner or missing
    A-->>U: 404 not found
  else owner
    A->>D: COUNT books on shelf 42
    D-->>A: current count
    alt count at limit
      A-->>U: 409 shelf is full
    else below limit
      A->>D: INSERT book is_read false
      A-->>U: 201 book
    end
  end
```

### Ownership isolation

Every shelf and book request is filtered by the authenticated user. A shelf or book owned by someone else is reported as not found by any identifier, revealing nothing.

- **Components:** spa, api, db
- **Modules:** shelves.views, books.views, common.querysets
- **Key functions:** get_object_or_404_for_user(user, model, pk), owned_queryset(user, model)

```mermaid
sequenceDiagram
  participant U as Vue SPA
  participant A as Django API
  participant D as PostgreSQL
  U->>A: PATCH /api/books/99 Bearer token
  A->>D: SELECT book 99 join shelf where owner is user
  D-->>A: row or none
  alt none
    A-->>U: 404 not found
  else owned
    A->>D: UPDATE book fields
    A-->>U: 200 book
  end
```
<!-- sdlc:auto:end runtime -->

<!-- sdlc:auto:start deployment-view -->
## Deployment View

| Name | Service | Runtime | Scaling | Environment |
|---|---|---|---|---|
| Vue SPA (S3 + CloudFront) | Static site hosting | Built Vue 3 assets served from S3 behind CloudFront | CDN edge cache, single build | dev |
| Django API (EC2) | Web server | Django 5.1 on gunicorn on a small EC2 instance | Single small instance, vertical scaling as users grow | dev |
| PostgreSQL (RDS) | Managed database | Amazon RDS for PostgreSQL 16 | Single small instance, storage autoscaling | dev |

| Source | Target | Protocol |
|---|---|---|
| Vue SPA (S3 + CloudFront) | Django API (EC2) | HTTPS |
| Django API (EC2) | PostgreSQL (RDS) | TLS/PostgreSQL |

```mermaid
graph LR
  n_Vue_SPA__S3___CloudFront_["Vue SPA (S3 + CloudFront)<br/>Static site hosting"]
  n_Django_API__EC2_["Django API (EC2)<br/>Web server"]
  n_PostgreSQL__RDS_["PostgreSQL (RDS)<br/>Managed database"]
  n_Vue_SPA__S3___CloudFront_ -->|"HTTPS"| n_Django_API__EC2_
  n_Django_API__EC2_ -->|"TLS/PostgreSQL"| n_PostgreSQL__RDS_
```
<!-- sdlc:auto:end deployment-view -->

<!-- sdlc:auto:start decisions -->
## Architecture Decisions

| Layer | Choice | ADR |
|---|---|---|
| Frontend | Vue 3 | [ADR-0001](adr/frontend.md) |
| Backend | Django 5.1 | [ADR-0002](adr/backend.md) |
| Database | PostgreSQL 16 | [ADR-0003](adr/database.md) |
| Cloud | AWS | [ADR-0004](adr/cloud.md) |
<!-- sdlc:auto:end decisions -->

<!-- sdlc:auto:start links -->
## Related Documents

- [Data Model](data-model.md)
- [API Specification](api/openapi.yaml)
- [Architecture Decision Records](adr/README.md)
<!-- sdlc:auto:end links -->
