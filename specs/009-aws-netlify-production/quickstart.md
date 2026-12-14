# Quickstart Deployment & Validation Guide

**Feature**: `009-aws-netlify-production`  
**Date**: 2026-12-14

## 1. Configure Environment

```bash
cp .env.example .env
# Edit .env with strong DJANGO_SECRET_KEY, POSTGRES_PASSWORD, API_DOMAIN, ALLOWED_HOSTS, CORS_ALLOWED_ORIGINS, CSRF_TRUSTED_ORIGINS, and S3_BUCKET
```

## 2. Launch Production Stack on EC2 (Ubuntu, `ap-south-1`)

```bash
docker compose -f docker-compose.prod.yml up -d --build
```

Verify health endpoint:
```bash
curl -f https://${API_DOMAIN}/api/health/
```

## 3. Schedule Daily S3 Backup Cron

```bash
chmod +x scripts/backup_to_s3.sh scripts/restore_from_s3.sh
crontab -e
# Daily at 02:00 AM IST:
0 2 * * * /home/ubuntu/expense-tracker/scripts/backup_to_s3.sh >> /var/log/expense_backup.log 2>&1
```

## 4. Deploy Frontend to Netlify

- Connect repository on Netlify with base directory `frontend`, build command `npm run build`, publish directory `dist`.
- Set environment variable `VITE_API_BASE_URL=https://api.yourdomain.com/api`.
