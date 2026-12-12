# Research & Technical Decisions: Multi-Year Personal Expense Tracker

**Feature**: `001-expense-tracker` | **Date**: 2026-12-12

## 1. Exact Currency Precision (`Decimal(12, 2)`) Across Stack

- **Decision**: Store monetary amounts in PostgreSQL as `NUMERIC(12, 2)` via Django `models.DecimalField(max_digits=12, decimal_places=2)`, keep DRF `COERCE_DECIMAL_TO_STRING = True` so JSON payloads transmit amounts as exact decimal strings (e.g., `"1250.50"`), and format on the frontend using `Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', minimumFractionDigits: 2, maximumFractionDigits: 2 })`.
- **Rationale**: IEEE-754 floating-point numbers (`float` / JS `number`) introduce binary rounding errors on base-10 decimals. Keeping `Decimal` in Python/PostgreSQL and string serialization over JSON guarantees exact paisa-level arithmetic for multi-year aggregations.
- **Alternatives Considered**:
  - Storing integer paise (`BigIntegerField`): Eliminates float issues in DB, but requires dividing/multiplying by 100 at every serializer, filter, and CSV boundary and diverges from the constitution's explicit `Decimal(12, 2)` requirement.

## 2. Category ("For What") Modeling & Strict Validation

- **Decision**: Model `UserCategory` with `name` (`CharField(max_length=64)`), `user` (`ForeignKey(User, null=True, blank=True, on_delete=CASCADE)`), and `is_default` (`BooleanField(default=False)`). Seed the 10 system-wide default categories (`Food`, `Fuel`, `Groceries`, `Bills & Recharge`, `Shopping`, `Travel`, `Medical`, `Subscriptions`, `Family`, `Other`) with `user=None, is_default=True` in a Django data migration. Enforce case-insensitive uniqueness per user (and against system defaults) via model/serializer validation and database unique constraints.
- **Rationale**: Using a foreign key from `Transaction.category` to `UserCategory` enables strict referential integrity, supports the composite index `(user, transaction_date, payment_way, category)`, and makes default categories immediately available to all users (including test users) without relying on post-save signals.
- **Alternatives Considered**:
  - Seeding 10 `UserCategory` rows per user on registration: Duplicates rows for every user and requires signals/hooks whenever a user is created in tests or CLI.
  - Plain `CharField` on `Transaction`: Harder to manage user-scoped custom category dropdowns and lacks referential integrity.

## 3. Payment Way Enum & Entry Type Derivation

- **Decision**: Define `PaymentWay` as a `models.TextChoices` enum on `Transaction` containing the exact 11 required options (`GPay UPI`, `GPay Rewards`, `Amazon Pay UPI`, `Amazon Pay Later`, `Amazon Pay Wallet`, `Amazon Pay Gift Card`, `Debit Card`, `ATM`, `ICICI Credit Card`, `Send by Brother`, `Salary`). Define `EntryType` (`expense`, `income`) as `models.TextChoices` derived automatically from `payment_way` (`Salary` and `Send by Brother` -> `income`; the other 9 -> `expense`).
- **Rationale**: Storing `entry_type` alongside `payment_way` makes PostgreSQL conditional aggregations (`SUM` of inflows vs. outflows) straightforward and fast, while deriving it from `payment_way` prevents contradictory records.
- **Alternatives Considered**:
  - Computing `entry_type` purely in Python at read time: Prevents direct SQL `GROUP BY entry_type` / `Case` aggregations on large multi-year datasets.

## 4. Composite Indexing & `django-filter` Query Alignment

- **Decision**: Add `models.Index(fields=["user", "transaction_date", "payment_way", "category"], name="tx_user_date_pay_cat_idx")` on `Transaction` plus `ordering = ["-transaction_date", "-created_at"]`. Configure `TransactionFilter(django_filters.FilterSet)` with `date`, `start_date`, `end_date`, `month`, `year`, `payment_way`, `category`, and `search` (`notes__icontains`).
- **Rationale**: Every query is scoped to `request.user` first, then narrowed by date/range/month/year, payment way, and category, directly matching the leading columns of the composite index.
- **Alternatives Considered**:
  - Separate single-column indexes: Less effective for combined multi-filter queries across 5+ years of data.

## 5. Stateless JWT Authentication

- **Decision**: Use `djangorestframework-simplejwt` with `POST /api/auth/register/`, `POST /api/auth/login/` (returning `access` and `refresh` tokens + user info), `POST /api/auth/refresh/`, and `GET /api/auth/me/`. Set `DEFAULT_PERMISSION_CLASSES` to `IsAuthenticated` globally, overriding only on auth register/login/refresh and healthcheck endpoints.
- **Rationale**: Stateless JWT integrates cleanly with a decoupled React + Vite SPA, requires no server-side session store, and enforces strict per-user isolation on every endpoint.
- **Alternatives Considered**:
  - Django session/cookie auth: Adds CSRF complexity across separate frontend/backend container origins in development and production.

## 6. Docker Compose Multi-Year Persistence

- **Decision**: Define three services in `docker-compose.yml`: `postgres` (`postgres:16-alpine`), `backend` (Django + Gunicorn/runserver), and `frontend` (Vite dev / Nginx static build), with a named volume `pgdata:/var/lib/postgresql/data` attached to `postgres`. Configure `postgres` healthcheck (`pg_isready`) so `backend` waits for DB readiness before running `migrate` and starting.
- **Rationale**: Docker named volumes persist independently of container restarts, rebuilds, and `docker compose down` (unless `-v` is explicitly passed), ensuring multi-year financial records remain safe.
- **Alternatives Considered**:
  - Host bind mounts for PostgreSQL data: Prone to Windows/WSL2 file-permission and locking issues compared to Docker-managed named volumes.
