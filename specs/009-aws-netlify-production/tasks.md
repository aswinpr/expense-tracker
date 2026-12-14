---

description: "Task list for AWS EC2, S3 Backups & Netlify Production Deployment"
---

# Tasks: Production Deployment (AWS EC2, S3 Backups & Netlify)

**Input**: Design documents from `/specs/009-aws-netlify-production/`  
**Prerequisites**: [plan.md](file:///d:/project/expense-tracker/specs/009-aws-netlify-production/plan.md), [spec.md](file:///d:/project/expense-tracker/specs/009-aws-netlify-production/spec.md), [research.md](file:///d:/project/expense-tracker/specs/009-aws-netlify-production/research.md), [data-model.md](file:///d:/project/expense-tracker/specs/009-aws-netlify-production/data-model.md), [api-contracts.md](file:///d:/project/expense-tracker/specs/009-aws-netlify-production/contracts/api-contracts.md)

**Tests**: Automated `pytest` backend tests + production Docker Compose config/build validation are included.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (`US1`, `US2`, `US3`)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Environment & Dependencies)

**Purpose**: Document all production environment variables and add production WSGI/static dependencies.

- [X] T001 Create `.env.example` at repository root documenting `DJANGO_SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `API_DOMAIN`, `S3_BUCKET`, `AWS_DEFAULT_REGION`, and `VITE_API_BASE_URL`
- [X] T002 [P] Add `gunicorn>=22.0,<24.0` and `whitenoise>=6.7,<7.0` to `backend/requirements.txt`

---

## Phase 2: User Story 1 - Secure Production Backend & Automatic HTTPS (Priority: P1) 🎯 MVP

**Goal**: Harden Django production settings, verify database connectivity in `GET /api/health/`, create `backend/Dockerfile.prod` + `backend/entrypoint.prod.sh`, and configure `docker-compose.prod.yml` + `Caddyfile` for automatic Let's Encrypt HTTPS.

**Independent Test**: `GET /api/health/` returns `200 OK` with `{"status": "ok", "database": "ok"}`; `docker compose -f docker-compose.prod.yml config` validates cleanly; `Dockerfile.prod` builds cleanly.

### Tests for User Story 1

- [X] T003 [P] [US1] Add `pytest` test for `GET /api/health/` (unauthenticated `200 OK` + database status) in `backend/expenses/tests/test_auth.py`

### Implementation for User Story 1

- [X] T004 [US1] Harden `backend/config/settings.py` with `DEBUG`/`DJANGO_DEBUG`, `ALLOWED_HOSTS`/`DJANGO_ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `STATIC_ROOT`, `WhiteNoiseMiddleware`, `SECURE_PROXY_SSL_HEADER`, and conditional `not DEBUG` HTTPS cookie/HSTS security settings
- [X] T005 [US1] Update `HealthView` (`GET /api/health/`) in `backend/expenses/views.py` to verify PostgreSQL connectivity via `connection.ensure_connection()`
- [X] T006 [P] [US1] Create `backend/entrypoint.prod.sh` (running `migrate --noinput`, `collectstatic --noinput`, and `exec gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3`) and `backend/Dockerfile.prod` (Python 3.12-slim + Gunicorn)
- [X] T007 [P] [US1] Create `Caddyfile` and `docker-compose.prod.yml` at repository root (`db` with `postgres:16-alpine` and `postgres_data` named volume, `backend` built from `backend/Dockerfile.prod`, and `caddy:2-alpine` reverse proxy)

**Checkpoint**: Production backend runtime and automatic HTTPS stack are configured.

---

## Phase 3: User Story 2 - Multi-Year Database Persistence & Automated S3 Backups (Priority: P1)

**Goal**: Provide cron-ready `scripts/backup_to_s3.sh` (running `pg_dump`, compressing with `gzip`, uploading date-stamped `.sql.gz` snapshots to Amazon S3, and pruning local backups older than 7 days) and `scripts/restore_from_s3.sh`.

**Independent Test**: Scripts pass `bash -n` syntax validation, use `set -euo pipefail`, target `docker-compose.prod.yml` `db` service, and enforce 7-day local retention.

### Implementation for User Story 2

- [X] T008 [P] [US2] Create `scripts/backup_to_s3.sh` with `pg_dump`, `gzip`, `aws s3 cp`, and 7-day local retention cleanup
- [X] T009 [P] [US2] Create `scripts/restore_from_s3.sh` downloading a specified `.sql.gz` snapshot from S3 and restoring into the `db` service

**Checkpoint**: Automated S3 backup and restore scripts are ready for cron on EC2.

---

## Phase 4: User Story 3 - Netlify Production Frontend & SPA Routing (Priority: P2)

**Goal**: Configure Netlify build & SPA redirect rules (`frontend/netlify.toml` and `frontend/public/_redirects`) and verify `VITE_API_BASE_URL` production build.

**Independent Test**: `npm run build` in `frontend/` outputs `dist/_redirects` and builds cleanly with `VITE_API_BASE_URL`.

### Implementation for User Story 3

- [X] T010 [P] [US3] Create `frontend/netlify.toml` (build command `npm run build`, publish `dist`, SPA `/* -> /index.html` 200 redirect) and `frontend/public/_redirects` (`/* /index.html 200`)

**Checkpoint**: Frontend is ready for Netlify deployment.

---

## Phase 5: Polish & Verification

**Purpose**: Validate `docker-compose.prod.yml`, build production backend image, run full `pytest`, and run Vite production build.

- [X] T011 Run `docker compose -f docker-compose.prod.yml --env-file .env.example config` and `docker build -f backend/Dockerfile.prod -t expense-tracker-backend-prod ./backend` to verify production Docker build locally
- [X] T012 Run full backend `pytest` suite via `docker compose exec backend pytest`
- [X] T013 [P] Run frontend production build (`npm run build`) in `frontend/` and verify `dist/_redirects` exists
