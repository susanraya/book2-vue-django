<!-- sdlc:auto:start adr -->
# ADR-0004: Use AWS for Cloud

Status: Accepted  
Date: 2026-12-14

## Context and Problem Statement

Which Cloud technology does the project use? Decided in architecture v1.

## Considered Options

- AWS
- Fly.io
- Render

## Decision Outcome

Chosen option: AWS, because Approved stack. A small EC2 instance runs the Django API, S3+CloudFront serve the Vue SPA, and managed RDS runs PostgreSQL 16 cheaply at this scale.

## Consequences

Self-managed EC2 needs basic ops care versus a fully managed PaaS, but it keeps cost low and matches the one-web-server-plus-one-database sizing.
<!-- sdlc:auto:end adr -->