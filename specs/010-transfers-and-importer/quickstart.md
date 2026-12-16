# Quickstart Validation Guide: Transfers, Splits & Workbook Importer

**Feature**: `010-transfers-and-importer`  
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
