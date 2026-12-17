# Quickstart Validation Guide: Bulk Selection & Merchant Auto-Tagging Rules

**Feature**: `011-bulk-tagging-rules`  
**Date**: 2026-12-16

## 1. Apply Migration

```powershell
docker compose exec backend python manage.py migrate
```

## 2. Run Backend Test Suite

```powershell
docker compose exec backend pytest
```

## 3. Verify Frontend Build

```powershell
cd frontend; npm run build
```
