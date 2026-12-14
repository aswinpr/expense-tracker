# Implementation Plan: Production Deployment (AWS EC2, S3 Backups & Netlify)

**Branch**: `009-aws-netlify-production` | **Date**: 2026-12-14 | **Spec**: [spec.md](file:///d:/project/expense-tracker/specs/009-aws-netlify-production/spec.md)

**Input**: Feature specification from [spec.md](file:///d:/project/expense-tracker/specs/009-aws-netlify-production/spec.md)

## Summary

Configure the Expense Tracker for production deployment on AWS EC2 (`ap-south-1`) with `backend/Dockerfile.prod` (Python 3.12-slim + Gunicorn + entrypoint running `migrate` and `collectstatic`), `docker-compose.prod.yml` (`db` with `postgres:16-alpine` and `postgres_data` named volume, `backend`, and `caddy:2-alpine` with `Caddyfile` for automatic Let's Encrypt HTTPS), production security settings in `backend/config/settings.py`, DB-verified `GET /api/health/`, `.env.example`, `scripts/backup_to_s3.sh` and `scripts/restore_from_s3.sh`, and Netlify SPA configuration (`frontend/netlify.toml`, `frontend/public/_redirects`).

## Technical Context

**Language/Version**: Python 3.12 (Gunicorn + Django 5.1), Bash (`set -euo pipefail`), Vite 5 + React (`.js`/`.jsx`)

**Primary Dependencies**: `gunicorn`, `whitenoise`, `caddy:2-alpine`, `postgres:16-alpine`, AWS CLI (`aws s3 cp`), Netlify

**Storage**: PostgreSQL 16 in named Docker volume `postgres_data` + Amazon S3 (`ap-south-1`) gzipped SQL snapshots

**Testing**: `docker compose -f docker-compose.prod.yml config` validation, `pytest` (`GET /api/health/` + full 37+ suite), `npm run build`

**Target Platform**: AWS EC2 Ubuntu (`ap-south-1`) + Netlify

**Project Type**: Full-stack Dockerized web application

**Constraints**: Zero hardcoded secrets; `DEBUG=False` in production; 7-day local backup retention; non-destructive startup migrations; existing local dev & `pytest` preserved

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Exact Financial Precision & INR Formatting (NON-NEGOTIABLE)**: PASS — Unchanged.
- **II. Multi-Year Data Durability & Persistence**: PASS — Named `postgres_data` volume + automated daily `pg_dump` gzipped backups to Amazon S3 (`ap-south-1`) + restore script.
- **III. Query Performance & Composite Indexing**: PASS — Unchanged.
- **IV. Strict Validation & User Isolation**: PASS — Production `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`, secure cookies, and HSTS enabled when `DEBUG=False`.
- **V. Automated Endpoint Testing (NON-NEGOTIABLE)**: PASS — Health endpoint test added and full `pytest` suite verified.

## Project Structure

```text
.
├── .env.example                        # Documented production environment template
├── Caddyfile                           # Caddy 2 automatic HTTPS reverse proxy config
├── docker-compose.prod.yml             # Production stack: db (postgres:16-alpine), backend, caddy
├── backend/
│   ├── Dockerfile.prod                 # Python 3.12-slim + Gunicorn production image
│   ├── entrypoint.prod.sh              # Runs migrate --noinput, collectstatic --noinput, exec gunicorn
│   ├── requirements.txt                # Adds gunicorn and whitenoise
│   ├── config/settings.py              # Production security, WhiteNoise, STATIC_ROOT, CSRF_TRUSTED_ORIGINS
│   └── expenses/
│       ├── views.py                    # HealthView DB connectivity check
│       └── tests/test_auth.py          # GET /api/health/ test
├── frontend/
│   ├── netlify.toml                    # Netlify build & SPA redirect config
│   └── public/_redirects               # Netlify SPA fallback rule
└── scripts/
    ├── backup_to_s3.sh                 # Cron-ready pg_dump -> gzip -> S3 upload + 7-day pruning
    └── restore_from_s3.sh              # S3 download -> gunzip -> psql restore
```

## Complexity Tracking

No constitution violations or exceptions required.
