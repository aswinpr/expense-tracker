# Quickstart Validation Guide: In-Hand Cash Core Account

**Feature**: `013-in-hand-cash-account`  
**Date**: 2026-12-18

## 1. Apply Migration
```powershell
docker compose exec backend python manage.py migrate
```

## 2. Run Backend Tests
```powershell
docker compose exec backend pytest
```

## 3. Verify Frontend Build
```powershell
cd frontend; npm run build
```
