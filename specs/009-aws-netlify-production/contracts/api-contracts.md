# Contracts: Production Deployment & Health Endpoint

**Feature**: `009-aws-netlify-production`  
**Date**: 2026-12-14

## 1. `GET /api/health/`

**Auth**: Public (`AllowAny`, no JWT required)

**Response `200 OK`**:
```json
{
  "status": "ok",
  "database": "ok"
}
```
- Verifies Django and PostgreSQL connectivity via `django.db.connection.ensure_connection()`. Returns `503 Service Unavailable` if database connection fails.

## 2. Caddy Reverse Proxy (`Caddyfile`)

```caddyfile
{$API_DOMAIN} {
    encode gzip
    reverse_proxy backend:8000
}
```

## 3. Netlify Hosting (`frontend/netlify.toml` & `frontend/public/_redirects`)

- Build command: `npm run build`
- Publish directory: `dist`
- Redirect rule: `/* -> /index.html` (`status = 200`)
