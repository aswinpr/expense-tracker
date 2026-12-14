# Research: Production Deployment (AWS EC2, S3 Backups & Netlify)

**Feature**: `009-aws-netlify-production`  
**Date**: 2026-12-14

## Decisions & Rationale

### 1. Gunicorn + WhiteNoise Behind Caddy 2 Reverse Proxy
- **Decision**: Run Django via `gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3` inside `backend/Dockerfile.prod` with `whitenoise` serving `collectstatic` assets, placed behind `caddy:2-alpine` (`Caddyfile`) for automatic Let's Encrypt HTTPS termination.
- **Rationale**: Caddy 2 provisions and renews Let's Encrypt TLS certificates automatically with minimal config, sets `X-Forwarded-Proto: https`, and forwards traffic to `backend:8000` over the internal Docker network without exposing port 8000 publicly.

### 2. Conditional Production Security in `settings.py`
- **Decision**: Support `DEBUG`/`DJANGO_DEBUG`, `ALLOWED_HOSTS`/`DJANGO_ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")`, and enable `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `SECURE_HSTS_SECONDS` only when `not DEBUG`.
- **Rationale**: Keeps local Docker development (`DEBUG=True` over `http://localhost`) and `pytest` working identically while enforcing full HTTPS security headers in production (`DEBUG=False`).

### 3. Cron-Ready S3 Backup & Restore Scripts
- **Decision**: Provide `scripts/backup_to_s3.sh` (using `set -euo pipefail`, `docker compose -f docker-compose.prod.yml exec -T db pg_dump`, `gzip`, `aws s3 cp`, and `find ... -mtime +7 -delete`) and `scripts/restore_from_s3.sh` (`aws s3 cp`, `gunzip -c`, `psql`).
- **Rationale**: Ensures compressed off-site snapshots in Amazon S3 (`ap-south-1`), bounded local disk usage (7-day retention), and verified single-command recovery.

### 4. Netlify SPA Routing
- **Decision**: Add both `frontend/netlify.toml` (build command `npm run build`, publish `dist`, `/* -> /index.html` status 200 redirect) and `frontend/public/_redirects` (`/* /index.html 200`).
- **Rationale**: Guarantees client-side routes work on refresh regardless of whether Netlify reads `netlify.toml` or `_redirects` in `dist/`.
