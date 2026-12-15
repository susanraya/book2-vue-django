# Traceability Matrix

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start legend -->
Built from recorded links, not written by a model: requirement key → plan item (`source_stable_key`) → development ticket (`stable_key`) → the ticket's test steps → the last live deployment that started after the work finished. **AC tests** counts the story's acceptance criteria that have a test case, and those whose test cases all passed in the latest finished E2E run. **Tests** counts the tests written for the story, and **Result** how many last passed, how many failed and when, as of this page's generation; the Documentation tab shows them live.
<!-- sdlc:auto:end legend -->

<!-- sdlc:auto:start matrix -->
| Requirement | Epic | Title | Plan items | Sprint | Design | Code | Commits | Ticket | Test step | Tests | Result | AC tests | Deployed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| US-001 | EPIC-001 | Sign up with email and password | US-001, US-001-T1, US-001-T2, US-001-T3 | 1 | POST /api/auth/signup, api, db, spa, users | backend/app/api/api.py, backend/app/errors.py, backend/app/models.py, backend/app/serializers.py, backend/app/urls.py +13 more | cf76301 | delivered | succeeded | 0 | No tests | 0/3 tested · 0/3 passing | 183356ef88ca |
| US-002 | EPIC-001 | Sign in to an existing account | US-002 | 1 | POST /api/auth/signin, api, auth_tokens, db, spa, users | backend/app/api/api.py, backend/app/errors.py, backend/app/models.py, backend/app/serializers.py, backend/app/urls.py +6 more | 3f18109 | delivered | succeeded | 0 | No tests | 0/3 tested · 0/3 passing | 183356ef88ca |
| US-003 | EPIC-001 | Sign out and end the session | US-003 | 1 | POST /api/auth/signout, api, auth_tokens, spa | backend/app/api/api.py, backend/app/errors.py, backend/app/serializers.py, backend/app/urls.py, backend/tests/integration/test_signout.py +7 more | 98fff89 | delivered | succeeded | 0 | No tests | 0/2 tested · 0/2 passing | 183356ef88ca |
| US-004 | EPIC-001 | Restrict signed-out visitors to the sign-in page | US-004 | 2 | api, spa | — | — | not started | not run | 0 | No tests | 0/1 tested · 0/1 passing | — |
| US-005 | EPIC-002 | Create a shelf | US-005 | 2 | POST /api/shelves, api, db, shelves, spa | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-006 | EPIC-002 | View my shelves | US-006 | 2 | GET /api/shelves, api, shelves, spa | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-007 | EPIC-002 | Rename a shelf | US-007 | 2 | PATCH /api/shelves/{id}, api, shelves, spa | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-008 | EPIC-002 | Delete a shelf and its books | US-008 | 2 | DELETE /api/shelves/{id}, api, books, db, shelves, spa | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-009 | EPIC-003 | Add a book to a shelf | US-009 | 3 | POST /api/shelves/{id}/books, api, books, db, spa | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-010 | EPIC-003 | View a shelf's books newest-first | US-010 | 3 | GET /api/shelves/{id}/books, api, books, spa | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-011 | EPIC-003 | Mark a book read or not-read | US-011 | 3 | PATCH /api/books/{id}, api, books, spa | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-012 | EPIC-003 | Edit a book's title and author | US-012 | 3 | PATCH /api/books/{id}, api, books, spa | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-013 | EPIC-003 | Delete a book | US-013 | 3 | DELETE /api/books/{id}, api, books, spa | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-014 | EPIC-004 | See and change only my own shelves and books | US-014, US-014-T1, US-014-T2, US-014-T3, US-014-T4 | 4 | DELETE /api/books/{id}, DELETE /api/shelves/{id}, GET /api/shelves, GET /api/shelves/{id}/books, PATCH /api/books/{id}, PATCH /api/shelves/{id}, POST /api/shelves/{id}/books, api, books, db, shelves, users | — | — | not started | not run | 0 | No tests | 0/3 tested · 0/3 passing | — |
| US-015 | EPIC-005 | Use the app on desktop and mobile browsers | US-015 | 4 | spa | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-016 | EPIC-005 | Apply an app-wide shelf capacity setting | US-016 | 3 | POST /api/shelves/{id}/books, api, books, shelves | — | — | not started | not run | 0 | No tests | 0/2 tested · 0/2 passing | — |
| US-017 | EPIC-005 | Persist all data in PostgreSQL | US-017 | 1 | auth_tokens, books, db, shelves, users | README.md, backend/config/settings.py, backend/tests/integration/test_us017_persistence.py, backend/tests/unit/test_persistence.py | c929116 | delivered | succeeded | 0 | No tests | 0/2 tested · 0/2 passing | 183356ef88ca |
| US-018 | EPIC-005 | Keep email, payments and file uploads out of scope | US-018 | 2 | — | — | — | not started | not run | 0 | No tests | 0/1 tested · 0/1 passing | — |
<!-- sdlc:auto:end matrix -->
