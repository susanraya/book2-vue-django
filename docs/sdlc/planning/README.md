# Planning

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
### EPIC-001 · approved · source: planning:EPIC-001

Account access and session security: sign up, sign in, sign out, and restricting signed-out visitors to the sign-in page.

Covers email/password sign up, sign in, sign out, and session handling as user-observable outcomes. Assumption: because email is out of scope, there is no email verification or self-service password reset, so a forgotten password cannot be recovered by the user.

**Related:** US-001, US-002, US-003, US-004

### EPIC-002 · approved · source: planning:EPIC-002

Shelf management: create, view, rename, and delete personal shelves.

A signed-in user creates, renames and deletes shelves. Shelf names are at most 100 characters and unique per user, with a 'name is taken' message. Deleting a shelf permanently removes it and all its books behind a confirmation prompt. Assumption: deletions are permanent hard deletes with no undo or trash.

**Related:** US-005, US-006, US-007, US-008

### EPIC-003 · approved · source: planning:EPIC-003

Book management: add, view, toggle read status, edit, and delete books on a shelf, within a shelf capacity limit.

On a shelf a user adds books with a required title and author, views that shelf's books newest-first showing title, author and read status, toggles read/not-read, edits title and author, and deletes a book. Each shelf is capped at MAX_BOOKS_PER_SHELF books. Assumptions: a new book defaults to 'not read' (a simple boolean); the capacity is an app-wide setting defaulting to 50 applied to everyone; deletions are permanent hard deletes behind a confirmation prompt.

**Related:** US-009, US-010, US-011, US-012, US-013

### EPIC-004 · approved · source: planning:EPIC-004

Ownership isolation and access control: users only see and change their own data; others' data is reported as not found.

Strict ownership isolation: a user only sees and changes their own shelves and books, and another person's shelf or book is reported as 'not found' rather than revealing that it exists.

**Related:** US-014

### EPIC-005 · approved · source: planning:EPIC-005

Platform, data, and configuration: responsive web app on PostgreSQL, sized for low-volume use, with app-wide capacity settings and explicit exclusions.

The product is delivered as a responsive web app for desktop and mobile browsers backed by PostgreSQL, sized for low-volume personal use. Assumptions: no native mobile app; a single web server plus one PostgreSQL database with no stated deadline or performance SLA; MAX_BOOKS_PER_SHELF is an app-wide environment-variable setting defaulting to 50 applied uniformly to all users and shelves. Email, payments and file uploads are out of scope.

**Related:** US-015, US-016, US-017, US-018
<!-- sdlc:auto:end narrative -->
