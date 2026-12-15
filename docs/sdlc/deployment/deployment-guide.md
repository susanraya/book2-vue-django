# Deployment Guide

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start how-it-deploys -->
Pushes to `main` run `.github/workflows/deploy.yml`, which builds the API image (if there is a backend) and deploys the SPA to AWS Amplify. Commits touching only `docs/sdlc/**` don't deploy. Deployments can also be started from the platform's Deployment tab.
<!-- sdlc:auto:end how-it-deploys -->

<!-- sdlc:auto:start environments -->
| Name | Service | Runtime | Scaling | Environment |
|---|---|---|---|---|
| Vue SPA (S3 + CloudFront) | Static site hosting | Built Vue 3 assets served from S3 behind CloudFront | CDN edge cache, single build | dev |
| Django API (EC2) | Web server | Django 5.1 on gunicorn on a small EC2 instance | Single small instance, vertical scaling as users grow | dev |
| PostgreSQL (RDS) | Managed database | Amazon RDS for PostgreSQL 16 | Single small instance, storage autoscaling | dev |
<!-- sdlc:auto:end environments -->

<!-- sdlc:auto:start live -->
**Frontend URL:** https://p7b5cbb13a122.dshared.amplifyapp.local

**Backend URL:** https://7b5cbb13a122.local.awsapprunner.local

**Database:** PostgreSQL · aisdlc_7b5cbb13a122

**Version:** 749576c75b61

**Commit:** `749576c`

**Finished:** 2026-12-15
<!-- sdlc:auto:end live -->

<!-- sdlc:auto:start topology -->
```mermaid
graph LR
  n_Vue_SPA__S3___CloudFront_["Vue SPA (S3 + CloudFront)<br/>Static site hosting"]
  n_Django_API__EC2_["Django API (EC2)<br/>Web server"]
  n_PostgreSQL__RDS_["PostgreSQL (RDS)<br/>Managed database"]
  n_Vue_SPA__S3___CloudFront_ -->|"HTTPS"| n_Django_API__EC2_
  n_Django_API__EC2_ -->|"TLS/PostgreSQL"| n_PostgreSQL__RDS_
```
<!-- sdlc:auto:end topology -->
