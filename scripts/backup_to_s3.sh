#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

if [[ -f ".env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source ".env"
  set +a
fi

: "${POSTGRES_DB:?POSTGRES_DB must be set}"
: "${POSTGRES_USER:?POSTGRES_USER must be set}"
: "${S3_BUCKET:?S3_BUCKET must be set}"

BACKUP_DIR="${PROJECT_DIR}/backups"
mkdir -p "$BACKUP_DIR"

TIMESTAMP="$(date -u +%Y%m%d_%H%M%S)"
FILENAME="expense_tracker_${TIMESTAMP}.sql.gz"
FILEPATH="${BACKUP_DIR}/${FILENAME}"

echo "[$(date -u +%FT%TZ)] Starting PostgreSQL backup..."
docker compose -f docker-compose.prod.yml exec -T db \
  pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" --no-owner --no-acl \
  | gzip -9 > "$FILEPATH"

if [[ ! -s "$FILEPATH" ]]; then
  echo "Backup file is empty: $FILEPATH" >&2
  rm -f "$FILEPATH"
  exit 1
fi

echo "[$(date -u +%FT%TZ)] Uploading $FILENAME to s3://${S3_BUCKET}/backups/${FILENAME}..."
aws s3 cp "$FILEPATH" "s3://${S3_BUCKET}/backups/${FILENAME}" --region "${AWS_DEFAULT_REGION:-ap-south-1}"

echo "[$(date -u +%FT%TZ)] Pruning local backups older than 7 days..."
find "$BACKUP_DIR" -type f -name "expense_tracker_*.sql.gz" -mtime +7 -delete

echo "[$(date -u +%FT%TZ)] Backup complete: $FILENAME"
