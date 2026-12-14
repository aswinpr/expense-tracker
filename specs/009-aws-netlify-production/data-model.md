# Data Model & Infrastructure Configuration

**Feature**: `009-aws-netlify-production`  
**Date**: 2026-12-14

## Database Schema Impact

**No Django model or migration changes.** Existing schema (`0001`–`0005`) is applied automatically on production container startup via `python manage.py migrate --noinput`.

## Persistent Volume & Backup Artifacts

- **PostgreSQL Volume**: Named Docker volume `postgres_data` mounted at `/var/lib/postgresql/data` in `docker-compose.prod.yml` (`db` service using `postgres:16-alpine`).
- **Caddy Volumes**: Named volumes `caddy_data` (`/data`) and `caddy_config` (`/config`) to persist Let's Encrypt TLS certificates across container restarts.
- **Backup Snapshot Naming**: `expense_tracker_YYYYMMDD_HHMMSS.sql.gz` stored locally in `./backups/` (7-day retention) and uploaded to `s3://${S3_BUCKET}/backups/`.

## Environment Configuration (`.env.example`)

- `DJANGO_SECRET_KEY`: Random production secret key (required when `DEBUG=False`)
- `DEBUG`: `False` in production
- `ALLOWED_HOSTS`: Comma-separated backend domain(s), e.g., `api.yourdomain.com`
- `CORS_ALLOWED_ORIGINS`: Comma-separated frontend URL(s), e.g., `https://your-app.netlify.app`
- `CSRF_TRUSTED_ORIGINS`: Comma-separated trusted HTTPS origins, e.g., `https://api.yourdomain.com,https://your-app.netlify.app`
- `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`: PostgreSQL 16 credentials
- `API_DOMAIN`: Public domain for Caddy Let's Encrypt TLS (e.g., `api.yourdomain.com`)
- `S3_BUCKET`: Target Amazon S3 bucket name for daily backups
- `AWS_DEFAULT_REGION`: `ap-south-1`
- `VITE_API_BASE_URL`: Production API URL for Netlify build (e.g., `https://api.yourdomain.com/api`)
