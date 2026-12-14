<!-- sdlc:auto:start adr -->
# ADR-0002: Use Django 5.1 for Backend

Status: Accepted  
Date: 2026-12-14

## Context and Problem Statement

Which Backend technology does the project use? Decided in architecture v1.

## Considered Options

- Django 5.1
- FastAPI
- Express

## Decision Outcome

Chosen option: Django 5.1, because Approved stack. Provides authentication with hashed passwords, the ORM for shelves and books, and request handling; Django REST Framework (already in the scaffold) supplies the REST endpoints and token authentication for the opaque session.

## Consequences

Token-based sessions are used instead of Django's default cookie sessions because the SPA and API are different origins; a small auth_tokens table holds the opaque tokens.
<!-- sdlc:auto:end adr -->