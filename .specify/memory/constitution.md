<!--
Sync Impact Report
- Version change: template (unversioned) -> 1.0.0
- Modified principles:
  - [PRINCIPLE_1_NAME] -> I. Exact Financial Precision & INR Formatting (NON-NEGOTIABLE)
  - [PRINCIPLE_2_NAME] -> II. Multi-Year Data Durability & Persistence
  - [PRINCIPLE_3_NAME] -> III. Query Performance & Composite Indexing
  - [PRINCIPLE_4_NAME] -> IV. Strict Validation & User Isolation
  - [PRINCIPLE_5_NAME] -> V. Automated Endpoint Testing (NON-NEGOTIABLE)
- Added sections:
  - Technology Stack & Architecture Constraints
  - Development Workflow & Quality Gates
- Removed sections: None
- Follow-up TODOs: None
-->
# Expense Tracker Constitution

## Core Principles

### I. Exact Financial Precision & INR Formatting (NON-NEGOTIABLE)

All monetary amounts MUST be stored in PostgreSQL using exact `Decimal(12, 2)` precision and processed without floating-point (`float`) intermediate arithmetic. All user-facing currency values MUST be formatted in Indian Rupees (`INR`, `₹`).

**Rationale**: Floating-point rounding errors corrupt financial totals across multi-year ledgers; fixed-point decimal storage guarantees exact paisa-level accuracy.

### II. Multi-Year Data Durability & Persistence

All persistent application data MUST be stored in PostgreSQL backed by Docker Compose persistent named volumes so entered records survive container restarts, rebuilds, and multi-year upgrades. Destructive schema migrations or volume resets MUST NOT be executed without explicit backup and migration verification.

**Rationale**: A personal expense tracker spanning multiple years loses its core value if historical records are ephemeral or lost during container lifecycle events.

### III. Query Performance & Composite Indexing

The primary expense transaction model MUST define and maintain a composite database index on `(user, transaction_date, payment_way, category)`. Server-side filtering via `django-filter` MUST align with indexed columns to prevent full-table scans as multi-year data grows.

**Rationale**: Multi-year transaction histories grow continuously; aligning API filters with composite indexing preserves responsive query performance over time.

### IV. Strict Validation & User Isolation

All categorical fields (including `payment_way` and `category`) MUST enforce strict dropdown/choice validation at both the backend API/model layer and the frontend UI, rejecting arbitrary or unvalidated values. All resource endpoints MUST require valid JWT authentication and enforce strict per-user ownership so users can access and mutate only their own records.

**Rationale**: Strict choice validation keeps multi-year aggregations consistent, while JWT-enforced ownership prevents unauthorized cross-user data access.

### V. Automated Endpoint Testing (NON-NEGOTIABLE)

Automated backend unit and API tests MUST be implemented and maintained for every endpoint, covering JWT authentication, CRUD operations, `django-filter` queries, strict dropdown validation, `Decimal(12, 2)` precision, and per-user access isolation. Feature work MUST NOT be considered complete until the full backend test suite passes without skipped or relaxed assertions.

**Rationale**: Comprehensive endpoint tests prevent regressions in financial calculations, authorization boundaries, and validation rules across future years of maintenance.

## Technology Stack & Architecture Constraints

- **Frontend**: React, Vite, and Tailwind CSS.
- **Backend**: Django REST Framework (DRF) with `django-filter` and PostgreSQL.
- **Authentication**: Stateless JWT authentication protecting all non-auth API endpoints.
- **Containerization & Persistence**: Docker Compose orchestrating frontend, backend, and PostgreSQL services with persistent named volumes for database storage.
- **Data Integrity**: Exact `Decimal(12, 2)` currency storage formatted in INR (`₹`), composite index on `(user, transaction_date, payment_way, category)`, and strict dropdown choice enforcement.

## Development Workflow & Quality Gates

- **Spec-Driven Delivery**: All features MUST progress through specification, technical planning, task breakdown, and implementation in compliance with this constitution.
- **Testing Gate**: Every endpoint addition or modification MUST include automated backend unit tests and pass the full test suite before acceptance.
- **Contract Alignment**: Frontend dropdown options, validation rules, and INR (`₹`) display formatting MUST remain synchronized with backend serializer/model definitions and `Decimal(12, 2)` API payloads.

## Governance

This constitution supersedes ad-hoc development practices for the Expense Tracker project. Amendments MUST document the rationale, increment the semantic version (`MAJOR` for backward-incompatible principle removals or redefinitions, `MINOR` for new principles or material expansions, `PATCH` for clarifications and non-semantic refinements), and update `Last Amended`. All specifications, implementation plans, and code reviews MUST verify compliance with the Core Principles and Technology Stack Constraints; any justified complexity or exception MUST be explicitly documented.

**Version**: 1.0.0 | **Ratified**: 2026-12-12 | **Last Amended**: 2026-12-12
