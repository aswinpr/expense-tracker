#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <backup-filename-or-s3-key>" >&2
  echo "Example: $0 expense_tracker_20261214_020000.sql.gz" >&2
  exit 1
fi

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

TARGET="$1"
FILENAME="$(basename "$TARGET")"
TMP_FILE="/tmp/${FILENAME}"

echo "[$(date -u +%FT%TZ)] Downloading s3://${S3_BUCKET}/backups/${FILENAME}..."
aws s3 cp "s3://${S3_BUCKET}/backups/${FILENAME}" "$TMP_FILE" --region "${AWS_DEFAULT_REGION:-ap-south-1}"

echo "[$(date -u +%FT%TZ)] Restoring into PostgreSQL database '${POSTGRES_DB}'..."
gunzip -c "$TMP_FILE" | docker compose -f docker-compose.prod.yml exec -T db \
  psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" --single-transaction

rm -f "$TMP_FILE"
echo "[$(date -u +%FT%TZ)] Restore complete."
