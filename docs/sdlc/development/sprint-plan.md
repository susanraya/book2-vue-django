# Sprint Plan

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start sprints -->
## Sprint 1: Sprint 1

Stand up PostgreSQL-backed infrastructure and deliver sign-up, sign-in and sign-out with hashed passwords

Capacity: 20 points · Committed: 18

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-001 | Story | Sign up with email and password | 8 | backend-agent | — |
| ↳ US-001-T1 | Task | Implement signup endpoint with validation and password hashing | — | backend-agent | — |
| ↳ US-001-T2 | Task | Build sign-up form UI with inline validation messages | — | frontend-agent | — |
| ↳ US-001-T3 | Task | Add signup endpoint test suite | — | qa-agent | — |
| US-002 | Story | Sign in to an existing account | 5 | backend-agent | US-001 |
| US-003 | Story | Sign out and end the session | 2 | backend-agent | US-002 |
| US-017 | Story | Persist all data in PostgreSQL | 3 | devops-agent | — |

## Sprint 2: Sprint 2

Restrict signed-out visitors to the sign-in page and deliver full shelf management (create, list, rename, delete)

Capacity: 20 points · Committed: 18

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-004 | Story | Restrict signed-out visitors to the sign-in page | 3 | frontend-agent | US-002 |
| US-005 | Story | Create a shelf | 5 | backend-agent | US-002 |
| US-006 | Story | View my shelves | 3 | frontend-agent | US-005 |
| US-007 | Story | Rename a shelf | 3 | backend-agent | US-005 |
| US-008 | Story | Delete a shelf and its books | 3 | backend-agent | US-005 |
| US-018 | Story | Keep email, payments and file uploads out of scope | 1 | qa-agent | — |

## Sprint 3: Sprint 3

Deliver book management on a shelf (add, list, toggle read, edit, delete) and the app-wide shelf-capacity setting

Capacity: 20 points · Committed: 18

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-009 | Story | Add a book to a shelf | 5 | backend-agent | US-005 |
| US-010 | Story | View a shelf's books newest-first | 3 | frontend-agent | US-009 |
| US-011 | Story | Mark a book read or not-read | 2 | backend-agent | US-009 |
| US-012 | Story | Edit a book's title and author | 3 | backend-agent | US-009 |
| US-013 | Story | Delete a book | 3 | backend-agent | US-009 |
| US-016 | Story | Apply an app-wide shelf capacity setting | 2 | backend-agent | US-009 |

## Sprint 4: Sprint 4

Harden ownership isolation across all endpoints, apply responsive layout, and verify out-of-scope items stay out

Capacity: 20 points · Committed: 11

| Key | Type | Title | Points | Role | Depends on |
|---|---|---|---|---|---|
| US-014 | Story | See and change only my own shelves and books | 8 | security-agent | US-005, US-009 |
| ↳ US-014-T1 | Task | Add ownership-scoped queryset filtering to shelf and book endpoints | — | backend-agent | — |
| ↳ US-014-T2 | Task | Return 404 for cross-user shelf/book access | — | backend-agent | — |
| ↳ US-014-T3 | Task | Add automated cross-user isolation tests | — | qa-agent | — |
| ↳ US-014-T4 | Task | Security review of ownership enforcement | — | security-agent | — |
| US-015 | Story | Use the app on desktop and mobile browsers | 3 | frontend-agent | US-006, US-010 |

## Unscheduled

_Nothing unscheduled._
<!-- sdlc:auto:end sprints -->
