# Quickstart Validation Guide: Quick-Entry UI & Simultaneous Multi-Filter Bar

**Feature**: `008-quick-entry-multi-filter`  
**Date**: 2026-12-14

## 1. Run Backend Test Suite

```powershell
docker compose exec backend pytest
```

Expected: All existing and new multi-filter / `filtered_totals` tests pass with zero failures.

## 2. Verify Frontend Build

```powershell
cd frontend; npm run build
```

Expected: Clean Vite production build with zero errors.

## 3. End-to-End UI Checks

1. **Quick-Entry Bar**: Press `N` outside inputs → Amount focuses. Click `+100`, `+50`, pick `Today`, select `Food` + `SBI Bank Account`, click `Save & Add Another` → entry saves, account balance updates, Amount/Note clear for rapid next entry.
2. **Simultaneous Multi-Filter**: Select 2 accounts + 2 categories + `Min ₹500` + `This Month` + keyword search → removable pill chips and live `Filtered Count / Outflows / Inflows / Net` update immediately.
3. **URL Persistence**: Refresh the browser → active filters and results persist from `URLSearchParams`.
