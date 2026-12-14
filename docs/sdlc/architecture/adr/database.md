<!-- sdlc:auto:start adr -->
# ADR-0003: Use PostgreSQL 16 for Database

Status: Accepted  
Date: 2026-12-14

## Context and Problem Statement

Which Database technology does the project use? Decided in architecture v1.

## Considered Options

- PostgreSQL 16
- MySQL
- SQLite

## Decision Outcome

Chosen option: PostgreSQL 16, because Approved stack. A unique constraint on (user, name) enforces the per-user 'name is taken' rule and an ON DELETE CASCADE removes a shelf's books atomically, keeping data correct under concurrent requests.

## Consequences

A full relational database is more than a single-user app strictly needs, but it is the approved store and gives durability across restarts (NFR-007) with headroom to the low thousands of users.
<!-- sdlc:auto:end adr -->