# Product Requirements

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start narrative -->
## Summary

### REQ-STACK · approved · source: requirements:stack

Technology stack approved by the product owner; build against exactly these choices.

Backend: Django 5.1. Frontend: Vue 3. Database: PostgreSQL 16. Cloud: AWS. Requirements state these are the exact technologies to design against, with no substitutions.

### REQ-SERVICES · approved · source: requirements:stack

Infrastructure is a single small AWS web server plus one managed AWS RDS PostgreSQL database, sized for low-traffic personal use.

AWS is the available option and comfortably covers a low-traffic app with no performance SLA; a small instance plus managed RDS Postgres is cheap at this size with room to grow from tens into the low thousands of users. PostgreSQL 16 enforces the per-user unique shelf-name rule via a single database constraint and the 'deleting a shelf removes its books' rule via a one-line cascade, keeping data correct under concurrent requests.

### REQ-SCOPE · approved · source: requirements:scope

Defines what this lightweight-delivery version includes and explicitly excludes.

In scope: email/password sign up, sign in, sign out; sign-in page as the only view for signed-out visitors; create/rename/delete shelves with per-user unique names up to 100 characters; deleting a shelf cascades to delete its books; add/edit/delete books with required title and author; view a shelf's books newest-first with title, author, read status; toggle read/not-read; per-shelf book limit (MAX_BOOKS_PER_SHELF, default 50) applied app-wide; others' shelves/books reported as 'not found'; session-cookie login with hashed passwords, no password reset; permanent deletions behind a confirmation prompt, no undo/trash; responsive web app for desktop and mobile browsers, no native app. Out of scope: email (including verification/password-reset emails), payments/billing, file uploads (e.g. cover images).

### REQ-FEAT-SIGNIN · approved · source: requirements:feature:Sign-in & accounts

Email/password account creation, sign-in, sign-out, and restricting signed-out visitors to the sign-in page.

- Sign up with email and password: account not created and visitor told why if email already registered, missing fields, or malformed email.
- Sign in: correct email/password reaches shelves and books; wrong email or password shows one generic message and does not sign the user in.
- Sign out: ends the session and returns to the sign-in page.
- Sign-in page only for signed-out visitors: opening the app or any shelf/book URL directly while signed out shows only the sign-in/sign-up page, never shelf or book content.

### REQ-FEAT-SHELVES · approved · source: requirements:feature:My shelves

Create, view, rename, and delete personal shelves with per-user unique names.

- Create a shelf: name 1-100 characters, unique among the user's own shelves; duplicate -> 'name is taken'; empty or too-long -> guidance that name is required and at most 100 characters.
- View my shelves: list of own shelves, open one to see its books; empty state invites creating a shelf when none exist.
- Rename a shelf: re-applies the same uniqueness and length rules, same messages.
- Delete a shelf and its books: confirmation prompt required; confirming permanently removes the shelf and all its books with no undo/trash; cancelling leaves everything unchanged.

### REQ-FEAT-BOOKS · approved · source: requirements:feature:Books on a shelf

Add, view, toggle read status, edit, and delete books on a shelf, with a per-shelf capacity limit.

- Add a book: required title and author; new book defaults to 'not read'; missing field rejected with guidance; shelf already at its book limit -> book not added, 'shelf is full' message.
- View a shelf's books newest-first: each shows title, author, read/not-read status; empty state invites adding a book when the shelf has none.
- Mark a book read or not-read: toggle, with the new status shown.
- Edit a book's title and author: both remain required; an edit leaving either empty is rejected with guidance.
- Delete a book: confirmation prompt required; confirming permanently removes the book with no undo/trash; cancelling leaves it in place.

### REQ-FEAT-SETTINGS · approved · source: requirements:feature:App settings

A single app-wide setting controls the per-shelf book capacity for every user.

The per-shelf book limit comes from one app-wide setting (MAX_BOOKS_PER_SHELF), defaulting to 50. When the operator changes it, the new limit applies uniformly to every user and every shelf -- never configured per-user or per-shelf.

### REQ-NFR-001 · approved · source: requirements:NFR-001

[security] Passwords are stored only as a hash, never in plain text.

User passwords are stored only as a hash and never in plain text, so a password cannot be read back from stored data.

### REQ-NFR-002 · approved · source: requirements:NFR-002

[security] Sessions end on sign-out or expiry and cannot reach any page or data afterward.

When a user signs out or their session expires, that session can no longer reach any page or data; the attempt is refused and the user is sent to the sign-in page.

### REQ-NFR-003 · approved · source: requirements:NFR-003

[security] Sign-in failures use one generic message that does not reveal whether the email is registered.

A wrong email or password shows a single generic invalid-credentials message that does not reveal whether the email is registered.

### REQ-NFR-004 · approved · source: requirements:NFR-004

[privacy] Each user sees and changes only their own shelves and books.

A signed-in user sees and can change only their own shelves and books. A shelf or book belonging to another user is reported as 'not found' by any identifier, revealing no detail and leaving the other user's data unchanged.

### REQ-NFR-005 · approved · source: requirements:NFR-005

[security, accepted risk] No self-service password recovery because email is out of scope.

Because email is out of scope, no password-reset or email-verification option is offered, so a user who forgets their password cannot recover it themselves. Explicitly accepted as a risk.

### REQ-NFR-006 · approved · source: requirements:NFR-006

[compatibility] Responsive web app usable on current desktop and mobile browsers.

The app's layout stays usable and keeps every action reachable on current desktop and mobile browsers, with no native app required.

### REQ-NFR-007 · approved · source: requirements:NFR-007

[availability] Data survives application restarts.

All accounts, shelves and books are stored durably so the same data is still present and readable after the application restarts.

### REQ-NFR-008 · approved · source: requirements:NFR-008

[scalability] Sized for low-volume personal use on one small web server plus one PostgreSQL database.

Target: tens up to the low thousands of users with modest data each, running on a single small web server plus one PostgreSQL database.

### REQ-NFR-009 · approved · source: requirements:NFR-009

[performance, accepted risk] No committed response-time or throughput target.

No response-time or throughput target is committed for this low-volume personal-use app; there is no stated performance service level. Explicitly accepted as a risk.

### REQ-NFR-010 · approved · source: requirements:NFR-010

[maintainability] Shelf capacity is configured in one place via a single environment variable.

The per-shelf book limit is configured in one place through a single app-wide environment variable (MAX_BOOKS_PER_SHELF) defaulting to 50, so capacity is changed once and applied to everyone consistently.
<!-- sdlc:auto:end narrative -->

<!-- sdlc:auto:start summary -->
**Requirements version:** v1  
**Delivery scope:** lightweight  
**Approved:** 2026-12-14

**Capabilities in scope:** Email-and-password sign up, sign in and sign out, Sign-in page as the only view for signed-out visitors, Create personal shelves with names up to 100 characters, Per-user unique shelf names with a 'name is taken' message, Rename a shelf (re-checking uniqueness and length), Delete a shelf, removing all of its books, Add a book to a shelf with required title and author, View a shelf's books newest-first with title, author, read status, Mark a book as read or not-read, Edit a book's title and author, Delete a book, Per-shelf book limit with a 'shelf is full' message, Others' shelves and books reported as 'not found', Session-cookie login with hashed passwords, no password reset, New books default to 'not read', toggled on or off by the user, Permanent deletion behind a confirmation prompt, no undo or trash, A single app-wide shelf capacity of 50 books applied to everyone, Responsive web app for desktop and mobile browsers, no native app

**Approved technology stack:**

| Layer | Choice | Rationale |
|---|---|---|
| backend | Django | — |
| cloud | AWS | A single small web server plus one PostgreSQL database is all this app needs, and AWS runs both cheaply at this size (a small instance plus managed RDS Postgres), with room to grow should your user count climb from tens into the low thousands. It is the available option and comfortably covers a low-traffic app with no performance SLA. |
| database | PostgreSQL | You explicitly asked for PostgreSQL, and it fits: the per-user unique shelf name (reported as 'name is taken') is enforced by a single database constraint, and 'deleting a shelf removes its books' is a one-line cascade rule, so the data stays correct even if two requests arrive at once. One modest database easily covers your low-volume, personal-use scale. |
| frontend | Vue | — |
<!-- sdlc:auto:end summary -->

<!-- sdlc:auto:start epics -->
## EPIC-001: Account Access and Session Security

Sign up, sign in and sign out for a personal bookshelf app using email and password. Signed-out visitors can only reach the sign-in page. Sessions and credential handling are stated as outcomes the user can observe. Assumption: because email is out of scope, there is no email verification or self-service password reset, so a forgotten password cannot be recovered by the user.

### US-001: Sign up with email and password

**Priority:** critical

> As a new visitor, I want to create an account with my email and a password, so that I can start building my personal bookshelf.

| ID | Given | When | Then |
|---|---|---|---|
| AC-001 | I am a signed-out visitor on the sign-up form | I submit a valid email and a password that is not already registered | my account is created, my password is stored only as a hash (never in plain text), and I am signed in or taken to the sign-in page |
| AC-002 | I am on the sign-up form | I submit an email that already has an account | the account is not created and I am told the email is already registered |
| AC-003 | I am on the sign-up form | I submit with the email or password missing or the email malformed | the account is not created and I am told what to correct |

### US-002: Sign in to an existing account

**Priority:** critical

> As a registered user, I want to sign in with my email and password, so that I can access my shelves and books.

| ID | Given | When | Then |
|---|---|---|---|
| AC-004 | I have an account and am signed out | I submit my correct email and password | I am signed in and an authenticated session begins |
| AC-005 | I am on the sign-in form | I submit an email/password combination that is wrong | I am not signed in and I am shown a generic invalid-credentials message that does not reveal whether the email exists |
| AC-006 | I have forgotten my password | I look for a way to reset it | no password-reset or verification email option is offered, reflecting that email is out of scope and a forgotten password cannot be self-recovered |

### US-003: Sign out and end the session

**Priority:** high

> As a signed-in user, I want to sign out, so that my session ends and others using the device cannot reach my bookshelf.

| ID | Given | When | Then |
|---|---|---|---|
| AC-007 | I am signed in | I choose sign out | my session ends and I am returned to the sign-in page |
| AC-008 | my session has ended because I signed out or it expired | I try to use a previously authenticated session to reach any page or data | access is refused and I am sent to the sign-in page |

### US-004: Restrict signed-out visitors to the sign-in page

**Priority:** high

> As a product owner, I want signed-out visitors to see only the sign-in page, so that no shelves or books are exposed to anyone who is not authenticated.

| ID | Given | When | Then |
|---|---|---|---|
| AC-009 | I am a signed-out visitor | I open the application or request any shelves/books page directly | I am shown the sign-in (or sign-up) page and no shelf or book content |

## EPIC-002: Shelf Management

A signed-in user creates, renames and deletes shelves. Shelf names are at most 100 characters and unique per user, with a 'name is taken' message. Deleting a shelf permanently removes it and all its books behind a confirmation prompt. Assumption: deletions are permanent hard deletes with no undo or trash.

### US-005: Create a shelf

**Priority:** critical

> As a signed-in user, I want to create a shelf with a name, so that I can organise my books into collections.

| ID | Given | When | Then |
|---|---|---|---|
| AC-010 | I am signed in | I create a shelf with a name of 1 to 100 characters that I do not already use | the shelf is created and appears in my list of shelves |
| AC-011 | I am signed in and already have a shelf with a given name | I try to create another shelf with that same name | the shelf is not created and I am told 'name is taken' |
| AC-012 | I am creating a shelf | I submit an empty name or a name longer than 100 characters | the shelf is not created and I am told the name is required and must be at most 100 characters |

### US-006: View my shelves

**Priority:** high

> As a signed-in user, I want to see a list of my shelves, so that I can choose one to work with.

| ID | Given | When | Then |
|---|---|---|---|
| AC-013 | I am signed in and have one or more shelves | I open my shelves view | I see my shelves and can open one to view its books |
| AC-014 | I am signed in with no shelves yet | I open my shelves view | I see an empty state inviting me to create a shelf |

### US-007: Rename a shelf

**Priority:** medium

> As a signed-in user, I want to rename one of my shelves, so that I can correct or update its name.

| ID | Given | When | Then |
|---|---|---|---|
| AC-015 | I own a shelf | I rename it to a 1-to-100-character name I do not already use on another shelf | the shelf name is updated |
| AC-016 | I own a shelf | I rename it to a name that matches another of my shelves | the rename is rejected and I am told 'name is taken' |
| AC-017 | I own a shelf | I rename it to an empty name or a name longer than 100 characters | the rename is rejected and I am told the name is required and must be at most 100 characters |

### US-008: Delete a shelf and its books

**Priority:** high

> As a signed-in user, I want to delete a shelf, so that I can remove a collection I no longer want.

| ID | Given | When | Then |
|---|---|---|---|
| AC-018 | I own a shelf | I choose to delete it | I am shown a confirmation prompt before anything is removed |
| AC-019 | I am shown the delete confirmation prompt | I confirm the deletion | the shelf and all of its books are permanently removed with no undo or trash |
| AC-020 | I am shown the delete confirmation prompt | I cancel | the shelf and its books remain unchanged |

## EPIC-003: Book Management

On a shelf a user adds books with a required title and author, views that shelf's books newest-first showing title, author and read status, toggles read/not-read, edits title and author, and deletes a book. Each shelf is capped at MAX_BOOKS_PER_SHELF books. Assumptions: a new book defaults to 'not read' (a simple boolean); the capacity is an app-wide setting defaulting to 50 applied to everyone; deletions are permanent hard deletes behind a confirmation prompt.

### US-009: Add a book to a shelf

**Priority:** critical

> As a signed-in user, I want to add a book with a title and author to one of my shelves, so that I can record books in my collection.

| ID | Given | When | Then |
|---|---|---|---|
| AC-021 | I own a shelf that is below its book limit | I add a book with a non-empty title and a non-empty author | the book is added to that shelf and defaults to 'not read' |
| AC-022 | I am adding a book | I submit with the title or author missing | the book is not added and I am told both title and author are required |
| AC-023 | I own a shelf that already holds MAX_BOOKS_PER_SHELF books (default 50, an app-wide setting applied to everyone) | I try to add another book | the book is not added and I am told the shelf is full |

### US-010: View a shelf's books newest-first

**Priority:** high

> As a signed-in user, I want to see the books on a shelf newest-first with title, author and read status, so that I can review what is on that shelf.

| ID | Given | When | Then |
|---|---|---|---|
| AC-024 | I own a shelf with books | I open the shelf | its books are listed newest-added first, each showing title, author and read/not-read status |
| AC-025 | I own a shelf with no books | I open the shelf | I see an empty state inviting me to add a book |

### US-011: Mark a book read or not-read

**Priority:** high

> As a signed-in user, I want to toggle a book between read and not-read, so that I can track which books I have finished.

| ID | Given | When | Then |
|---|---|---|---|
| AC-026 | I own a book currently marked not-read | I mark it as read | its status changes to read and the new status is shown |
| AC-027 | I own a book currently marked read | I mark it as not-read | its status changes to not-read and the new status is shown |

### US-012: Edit a book's title and author

**Priority:** medium

> As a signed-in user, I want to edit a book's title and author, so that I can correct or update its details.

| ID | Given | When | Then |
|---|---|---|---|
| AC-028 | I own a book | I save edits with a non-empty title and a non-empty author | the book's title and author are updated |
| AC-029 | I am editing a book | I try to save with the title or author left empty | the edit is rejected and I am told both title and author are required |

### US-013: Delete a book

**Priority:** medium

> As a signed-in user, I want to delete a book from a shelf, so that I can remove books I no longer want to track.

| ID | Given | When | Then |
|---|---|---|---|
| AC-030 | I own a book | I choose to delete it | I am shown a confirmation prompt before it is removed |
| AC-031 | I am shown the delete confirmation prompt for a book | I confirm | the book is permanently removed from the shelf with no undo or trash |
| AC-032 | I am shown the delete confirmation prompt for a book | I cancel | the book remains on the shelf |

## EPIC-004: Ownership Isolation and Access Control

Strict ownership isolation: a user only sees and changes their own shelves and books, and another person's shelf or book is reported as 'not found' rather than revealing that it exists.

### US-014: See and change only my own shelves and books

**Priority:** critical

> As a signed-in user, I want my view and actions to be limited to my own shelves and books, so that my collection stays private and others cannot alter it.

| ID | Given | When | Then |
|---|---|---|---|
| AC-033 | I am signed in | I view my shelves and books | only shelves and books that I own are shown |
| AC-034 | I am signed in | I request a shelf or book that belongs to another user, by any identifier | the response is 'not found' and no detail about it is revealed |
| AC-035 | I am signed in | I attempt to rename, delete, edit, add to, or change the read status of a shelf or book owned by another user | the action is refused and reported as 'not found' and the other user's data is unchanged |

## EPIC-005: Platform, Data and Configuration

The product is delivered as a responsive web app for desktop and mobile browsers backed by PostgreSQL, sized for low-volume personal use. Assumptions surfaced here: no native mobile app; a single web server plus one PostgreSQL database with no stated deadline or performance SLA; MAX_BOOKS_PER_SHELF is an app-wide environment-variable setting defaulting to 50 applied uniformly to all users and shelves. Email, payments and file uploads are out of scope.

### US-015: Use the app on desktop and mobile browsers

**Priority:** medium

> As a user, I want a responsive web app that works on desktop and mobile browsers, so that I can manage my bookshelf from any device I have.

| ID | Given | When | Then |
|---|---|---|---|
| AC-036 | I open the app in a current desktop browser | I use any shelf or book screen | the layout is usable and all actions are reachable |
| AC-037 | I open the app in a current mobile browser | I use any shelf or book screen | the layout adapts to the smaller screen and all actions remain usable, with no native app required |

### US-016: Apply an app-wide shelf capacity setting

**Priority:** medium

> As a operator, I want the per-shelf book limit to come from a single app-wide setting defaulting to 50, so that capacity is configured in one place and applied to everyone consistently.

| ID | Given | When | Then |
|---|---|---|---|
| AC-038 | the MAX_BOOKS_PER_SHELF setting is not overridden | the app runs | every shelf for every user is limited to 50 books |
| AC-039 | the operator sets MAX_BOOKS_PER_SHELF to a different value via its environment variable | the app runs | the new limit applies uniformly to all users and all shelves, not per-user or per-shelf |

### US-017: Persist all data in PostgreSQL

**Priority:** high

> As a operator, I want all accounts, shelves and books stored in PostgreSQL, so that data is durable across restarts for this low-volume personal-use app.

| ID | Given | When | Then |
|---|---|---|---|
| AC-040 | a user has created shelves and books | the application restarts | the same accounts, shelves and books are still present, read from PostgreSQL |
| AC-041 | the deployment is sized for low-volume personal use with no stated performance SLA | the app is operated | a single web server plus one PostgreSQL database is sufficient |

### US-018: Keep email, payments and file uploads out of scope

**Priority:** low

> As a product owner, I want no email, payment or file-upload features in this version, so that the MVP stays focused on shelves and books.

| ID | Given | When | Then |
|---|---|---|---|
| AC-042 | I use any screen in the app | I look for email, billing/payment, or cover-image/file-upload features | none are present, consistent with those areas being out of scope |
<!-- sdlc:auto:end epics -->
