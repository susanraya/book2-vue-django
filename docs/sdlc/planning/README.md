# Planning

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
### EPIC-001 · approved · source: planning:EPIC-001

Delivers account sign-up, sign-in and sign-out with hashed passwords, and restricts signed-out visitors to the sign-in page only.

Goal: sign up, sign in and sign out for a personal bookshelf app using email and password, with sessions and credential handling stated as observable outcomes. Assumption: because email is out of scope, there is no email verification or self-service password reset, so a forgotten password cannot be recovered by the user.

**Related:** US-001, US-002, US-003, US-004

### EPIC-002 · approved · source: planning:EPIC-002

Covers shelf creation, listing, renaming and deletion for signed-in users, with uniqueness enforcement on shelf names per user.

Goal: a signed-in user creates, renames and deletes shelves. Shelf names are at most 100 characters and unique per user, with a 'name is taken' message on conflict. Deleting a shelf permanently removes it and all its books behind a confirmation prompt. Assumption: deletions are permanent hard deletes with no undo or trash.

**Related:** US-005, US-006, US-007, US-008

### EPIC-003 · approved · source: planning:EPIC-003

Covers adding, listing, toggling read status, editing and deleting books on a shelf, capped by an app-wide per-shelf limit.

Goal: on a shelf a user adds books with a required title and author, views that shelf's books newest-first showing title, author and read status, toggles read/not-read, edits title and author, and deletes a book. Each shelf is capped at MAX_BOOKS_PER_SHELF books. Assumptions: a new book defaults to 'not read' (a simple boolean); the capacity is an app-wide setting defaulting to 50 applied to everyone; deletions are permanent hard deletes behind a confirmation prompt.

**Related:** US-009, US-010, US-011, US-012, US-013

### EPIC-004 · approved · source: planning:EPIC-004

Enforces strict ownership isolation so users only see and change their own data, with other users' shelves/books reported as not found.

Goal: a user only sees and changes their own shelves and books, and another person's shelf or book is reported as 'not found' rather than revealing that it exists.

**Related:** US-014

### EPIC-005 · approved · source: planning:EPIC-005

Delivers the app as a responsive web app for desktop and mobile backed by PostgreSQL, sized for low-volume personal use, with email/payments/file-uploads kept out of scope.

Goal: responsive web app for desktop and mobile browsers backed by PostgreSQL, sized for low-volume personal use. Assumptions: no native mobile app; a single web server plus one PostgreSQL database with no stated deadline or performance SLA; MAX_BOOKS_PER_SHELF is an app-wide environment-variable setting defaulting to 50 applied uniformly to all users and shelves. Email, payments and file uploads are out of scope.

**Related:** US-015, US-016, US-017, US-018

### SPRINT-1 · approved · source: planning:Sprint 1

Stand up PostgreSQL-backed infrastructure and deliver sign-up, sign-in and sign-out with hashed passwords.

Capacity: 20. Items: EPIC-001 (epic, unassigned); US-001 Sign up with email and password (8 pts, backend-agent) with sub-tasks US-001-T1 signup endpoint with validation and password hashing (backend-agent), US-001-T2 sign-up form UI with inline validation (frontend-agent), US-001-T3 signup endpoint test suite (qa-agent); US-002 Sign in to an existing account (5 pts, backend-agent); US-003 Sign out and end the session (2 pts, backend-agent); US-017 Persist all data in PostgreSQL (3 pts, devops-agent).

**Related:** EPIC-001, US-001, US-002, US-003, US-017

### SPRINT-2 · approved · source: planning:Sprint 2

Restrict signed-out visitors to the sign-in page and deliver full shelf management: create, list, rename and delete.

Capacity: 20. Items: US-004 Restrict signed-out visitors to the sign-in page (3 pts, frontend-agent); EPIC-002 (epic, unassigned); US-005 Create a shelf (5 pts, backend-agent); US-006 View my shelves (3 pts, frontend-agent); US-007 Rename a shelf (3 pts, backend-agent); US-008 Delete a shelf and its books (3 pts, backend-agent).

**Related:** US-004, EPIC-002, US-005, US-006, US-007, US-008

### SPRINT-3 · approved · source: planning:Sprint 3

Deliver book management on a shelf (add, list, toggle read, edit, delete) and the app-wide shelf-capacity setting.

Capacity: 20. Items: EPIC-003 (epic, unassigned); US-009 Add a book to a shelf (5 pts, backend-agent); US-010 View a shelf's books newest-first (3 pts, frontend-agent); US-011 Mark a book read or not-read (2 pts, backend-agent); US-012 Edit a book's title and author (3 pts, backend-agent); US-013 Delete a book (3 pts, backend-agent); US-016 Apply an app-wide shelf capacity setting (2 pts, backend-agent).

**Related:** EPIC-003, US-009, US-010, US-011, US-012, US-013, US-016

### SPRINT-4 · approved · source: planning:Sprint 4

Harden ownership isolation across all endpoints, apply responsive layout, and verify out-of-scope items stay out.

Capacity: 20. Items: EPIC-004 (epic, unassigned); US-014 See and change only my own shelves and books (8 pts, security-agent) with sub-tasks US-014-T1 ownership-scoped queryset filtering on shelf/book endpoints (backend-agent), US-014-T2 return 404 for cross-user shelf/book access (backend-agent), US-014-T3 automated cross-user isolation tests (qa-agent), US-014-T4 security review of ownership enforcement (security-agent); US-015 Use the app on desktop and mobile browsers (3 pts, frontend-agent); US-018 Keep email, payments and file uploads out of scope (1 pt, qa-agent).

**Related:** EPIC-004, US-014, US-015, US-018
<!-- sdlc:auto:end narrative -->
