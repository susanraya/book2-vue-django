<!-- sdlc:auto:start adr -->
# ADR-0001: Use Vue 3 for Frontend

Status: Accepted  
Date: 2026-12-14

## Context and Problem Statement

Which Frontend technology does the project use? Decided in architecture v1.

## Considered Options

- Vue 3
- React
- Svelte

## Decision Outcome

Chosen option: Vue 3, because Approved stack. Built as a responsive SPA for desktop and mobile, holding the opaque session token and sending it as Authorization: Bearer; served as static assets from a separate origin to the API.

## Consequences

Being a separate origin from the API means no browser cookies cross between them, so session state is a Bearer token in app storage rather than a cookie; CORS must list the SPA origin.
<!-- sdlc:auto:end adr -->