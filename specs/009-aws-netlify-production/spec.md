# Feature Specification: Production Deployment (AWS EC2, S3 Backups & Netlify)

**Feature Branch**: `009-aws-netlify-production`

**Created**: 2026-12-14

**Status**: Draft

**Input**: User description: "Configure the Expense Tracker (including Accounts, Credit Limits, EMI Plans, Custom Payment Ways, Analytics, and Quick-Entry UI) for production deployment on an AWS EC2 Ubuntu instance (ap-south-1) using Docker Compose, with automated daily PostgreSQL backups to Amazon S3 and frontend hosting on Netlify.

Functional Requirements:
1. Production Environment & Security: Externalize all secrets and host settings in .env (DJANGO_SECRET_KEY, DEBUG=False, ALLOWED_HOSTS, CORS_ALLOWED_ORIGINS, CSRF_TRUSTED_ORIGINS, PostgreSQL credentials, and S3_BUCKET) with a documented .env.example template.
2. Backend Runtime & Automatic HTTPS: Run Django REST Framework via Gunicorn behind Caddy reverse proxy for automatic Let's Encrypt HTTPS, collectstatic, automatic database migrations on container startup, and a public GET /api/health/ endpoint.
3. Multi-Year PostgreSQL Persistence & S3 Backups: Persist PostgreSQL 16 data in a named Docker volume (postgres_data) and provide a cron-ready backup script (scripts/backup_to_s3.sh) that runs pg_dump, compresses with gzip, uploads date-stamped .sql.gz snapshots to Amazon S3, and retains local backups for 7 days, plus a restore script (scripts/restore_from_s3.sh).
4. Frontend Production Build: Configure Vite production API base URL (VITE_API_BASE_URL) and Netlify SPA routing rules (frontend/netlify.toml and frontend/public/_redirects) so client-side routes work on refresh."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Secure Production Backend & Automatic HTTPS (Priority: P1)

An operator deploying the Expense Tracker API to an AWS EC2 Ubuntu server (`ap-south-1`) configures environment secrets in `.env` (using a documented `.env.example` template) with debug mode disabled, explicit allowed hosts, CORS origins, and CSRF trusted origins. Starting the production stack launches the database, the production application server with automatic static-asset collection and non-destructive database migrations on startup, and an automatic HTTPS reverse proxy that terminates TLS and exposes a public health check endpoint.

**Why this priority**: Production security, automatic TLS, and reliable container startup are mandatory before exposing personal financial data over the internet.

**Independent Test**: Can be fully tested by validating the production compose configuration, verifying `.env.example` documents every required variable, confirming the health endpoint responds `200 OK` without authentication, and confirming debug mode is disabled in production.

**Acceptance Scenarios**:

1. **Given** an operator copies `.env.example` to `.env` and sets production secrets, hosts, and origins, **When** the production stack starts, **Then** the application runs with debug disabled, static files collected, database migrations applied automatically, and requests served over HTTPS with valid CORS/CSRF headers.
2. **Given** an external uptime monitor or reverse proxy health check calls the public health endpoint, **When** the backend and database are healthy, **Then** it returns `200 OK` without requiring authentication.

---

### User Story 2 - Multi-Year Database Persistence & Automated S3 Backups (Priority: P1)

All financial records (transactions, accounts, credit limits, EMI plans, and custom payment ways) persist in a named database volume across container restarts and upgrades. A cron-ready backup script dumps the database, compresses it with `gzip`, uploads a date-stamped `.sql.gz` snapshot to Amazon S3, and prunes local backups older than 7 days, while a companion restore script downloads and restores a chosen snapshot safely.

**Why this priority**: Multi-year financial ledgers require off-server encrypted cloud backups and verified point-in-time recovery.

**Independent Test**: Can be fully tested by running the backup script in dry-run or against a test database/S3 target (or verifying syntax, volume naming, retention pruning, and restore flow) and confirming local `.sql.gz` creation and 7-day cleanup logic.

**Acceptance Scenarios**:

1. **Given** the production database container is running with persistent storage, **When** the daily backup script executes, **Then** a compressed date-stamped `.sql.gz` dump is created, uploaded to the configured S3 bucket, and local backups older than 7 days are removed.
2. **Given** an operator needs to recover from a backup snapshot, **When** they run the restore script with a snapshot identifier, **Then** the script downloads the snapshot from S3, decompresses it, and restores it into the database container.

---

### User Story 3 - Netlify Production Frontend & SPA Routing (Priority: P2)

The frontend builds cleanly for production using a configurable API base URL pointing to the HTTPS backend domain, and includes Netlify hosting configuration and SPA redirect rules so refreshing any client-side route (e.g., `/login`, `/register`, `/`) serves `index.html` with `200 OK` instead of a 404 error.

**Why this priority**: Hosting the static frontend on Netlify with proper SPA routing ensures fast global delivery and seamless deep-link/refresh behavior.

**Independent Test**: Can be fully tested by running the production frontend build with `VITE_API_BASE_URL` set and verifying `frontend/netlify.toml` and `frontend/public/_redirects` are included in the build output.

**Acceptance Scenarios**:

1. **Given** the frontend is built for Netlify with `VITE_API_BASE_URL` configured, **When** a user visits or refreshes any client-side route on Netlify, **Then** the SPA routing rules serve `index.html` cleanly and API requests target the configured HTTPS backend.

---

### Edge Cases

- What happens if `.env` is missing required production secrets (such as `DJANGO_SECRET_KEY` or database password)? The application fails fast or warns clearly rather than silently starting with insecure defaults when `DEBUG=False`.
- What happens if a backup run fails mid-dump or `pg_dump` exits non-zero? The backup script exits immediately with a non-zero status (`set -euo pipefail`) and does not upload a partial/empty file to S3 or delete prior valid backups.
- What happens if `docker compose down` (without `-v`) is run during an upgrade? The named database volume (`postgres_data`) preserves 100% of stored financial data.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST externalize all production secrets and host/origin settings (`DJANGO_SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`, PostgreSQL credentials, `S3_BUCKET`, and `API_DOMAIN`) in `.env` and provide a complete, documented `.env.example` template.
- **FR-002**: System MUST provide a production container orchestration setup running the backend via a production WSGI server behind an automatic HTTPS reverse proxy, executing static-file collection and database migrations on startup, and exposing an unauthenticated health check endpoint (`GET /api/health/`).
- **FR-003**: System MUST persist PostgreSQL 16 data in a named volume (`postgres_data`) and provide a cron-ready backup script (`scripts/backup_to_s3.sh`) that dumps the database, compresses to `.sql.gz`, uploads to Amazon S3, and retains local backups for 7 days, plus a restore script (`scripts/restore_from_s3.sh`).
- **FR-004**: System MUST configure the frontend production build for `VITE_API_BASE_URL` and include Netlify SPA routing rules (`frontend/netlify.toml` and `frontend/public/_redirects`) so all client-side routes resolve cleanly on refresh.
- **FR-005**: System MUST preserve 100% of existing local development workflows and automated backend tests without regressions.

### Key Entities

- **Production Environment Configuration**: Key-value configuration template (`.env.example`) defining security, database, domain, and cloud backup parameters.
- **Database Snapshot**: A date-stamped, gzip-compressed SQL backup file stored locally for 7 days and archived in Amazon S3.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Production container configuration validates cleanly with zero syntax errors and exposes a working `GET /api/health/` endpoint returning `200 OK`.
- **SC-002**: 100% of required production secrets and origin settings are documented in `.env.example` with zero hardcoded production secrets in source control.
- **SC-003**: Backup and restore scripts handle failures safely (fail-fast on dump error, 7-day local retention) and target the persistent database volume.
- **SC-004**: Frontend production build completes with zero errors and outputs Netlify SPA redirect rules (`_redirects` and `netlify.toml`).

## Assumptions

- **EC2 Host Prerequisites**: The target AWS EC2 Ubuntu instance (`ap-south-1`) has Docker, Docker Compose, and AWS CLI (or IAM instance role with S3 `PutObject`/`GetObject` permissions) configured.
- **Domain DNS**: `API_DOMAIN` points to the EC2 instance's public IPv4 address on ports `80` and `443` so Let's Encrypt TLS certificate issuance succeeds automatically.
