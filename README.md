# Finance Dashboard Backend API

A role-based finance dashboard backend built with **FastAPI**, **SQLAlchemy**, and **SQLite**. It provides user management, financial record CRUD with filtering/pagination, aggregated dashboard analytics, and JWT-based authentication with role-based access control.

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Setup & Installation](#setup--installation)
- [Running the Server](#running-the-server)
- [API Documentation](#api-documentation)
- [Demo Credentials](#demo-credentials)
- [API Endpoints](#api-endpoints)
- [Role-Based Access Control](#role-based-access-control)
- [Running Tests](#running-tests)
- [Design Decisions & Assumptions](#design-decisions--assumptions)
- [Optional Enhancements Included](#optional-enhancements-included)

---

## Features

- **JWT Authentication** — Secure token-based auth with bcrypt password hashing
- **Role-Based Access Control** — Three roles (Viewer, Analyst, Admin) with enforced permissions
- **Financial Records CRUD** — Create, read, update, and soft-delete financial entries
- **Filtering & Search** — Filter records by type, category, date range, and description text
- **Pagination** — Configurable page size with total count metadata
- **Dashboard Analytics** — Aggregated summaries: totals, category breakdowns, monthly trends, recent activity
- **Input Validation** — Pydantic v2 schema validation with clear error responses
- **Rate Limiting** — Configurable per-minute rate limits via SlowAPI
- **Soft Delete** — Records are marked as deleted rather than permanently removed
- **Seed Data** — Auto-seeded demo users and 60 realistic financial records
- **Comprehensive Tests** — 30+ test cases covering auth, RBAC, CRUD, filtering, and analytics
- **Auto-generated API Docs** — Interactive Swagger UI and ReDoc

---

## Tech Stack

| Component       | Technology               |
|-----------------|--------------------------|
| Language        | Python 3.10+             |
| Framework       | FastAPI                  |
| ORM             | SQLAlchemy 2.0           |
| Database        | SQLite                   |
| Authentication  | JWT (python-jose)        |
| Password Hash   | bcrypt (passlib)         |
| Validation      | Pydantic v2              |
| Rate Limiting   | SlowAPI                  |
| Testing         | pytest + httpx           |

---

## Project Structure

```
assignment/
├── app/
│   ├── main.py                    # FastAPI app factory, lifespan, routers
│   ├── config.py                  # Settings via pydantic-settings
│   ├── database.py                # Engine, session, Base
│   ├── models/                    # SQLAlchemy ORM models
│   │   ├── user.py                # User model with RoleEnum
│   │   └── financial_record.py    # FinancialRecord model with RecordType
│   ├── schemas/                   # Pydantic request/response schemas
│   │   ├── user.py                # Auth, User CRUD schemas
│   │   ├── financial_record.py    # Record CRUD + pagination schemas
│   │   └── dashboard.py           # Dashboard summary schemas
│   ├── routers/                   # API route handlers
│   │   ├── auth.py                # POST /register, /login
│   │   ├── users.py               # GET/PATCH/DELETE /users
│   │   ├── financial_records.py   # CRUD /records
│   │   └── dashboard.py           # GET /dashboard/summary
│   ├── services/                  # Business logic layer
│   │   ├── user_service.py        # User CRUD logic
│   │   ├── financial_service.py   # Record CRUD + filtering
│   │   └── dashboard_service.py   # Aggregation queries
│   ├── middleware/                # Auth & RBAC
│   │   ├── auth.py                # JWT + password utilities
│   │   └── rbac.py                # Role-checking dependency factory
│   └── utils/
│       └── seed.py                # Demo data seeder
├── tests/                         # Test suite
│   ├── conftest.py                # Fixtures (in-memory DB, auth helpers)
│   ├── test_auth.py
│   ├── test_users.py
│   ├── test_financial_records.py
│   └── test_dashboard.py
├── requirements.txt
├── run.py                         # uvicorn entry point
└── README.md
```

---

## Setup & Installation

### Prerequisites

- Python 3.10 or higher
- pip

### Install Dependencies

```bash
# Create a virtual environment (recommended)
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

---

## Running the Server

```bash
python run.py
```

The server will start at **http://127.0.0.1:8000** with auto-reload enabled.

On first startup, the database is automatically created and seeded with demo data.

---

## API Documentation

FastAPI provides interactive API docs out of the box:

| Doc Type   | URL                                      |
|------------|------------------------------------------|
| Swagger UI | http://127.0.0.1:8000/docs               |
| ReDoc      | http://127.0.0.1:8000/redoc              |
| OpenAPI    | http://127.0.0.1:8000/openapi.json       |

---

## Demo Credentials

The seed script creates three users:

| Role    | Email               | Password     |
|---------|---------------------|--------------|
| Admin   | admin@finance.com   | admin123     |
| Analyst | analyst@finance.com | analyst123   |
| Viewer  | viewer@finance.com  | viewer123    |

### Quick Login

```bash
curl -X POST http://127.0.0.1:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@finance.com", "password": "admin123"}'
```

Use the returned `access_token` in the `Authorization: Bearer <token>` header for subsequent requests.

---

## API Endpoints

### Authentication

| Method | Endpoint              | Description              | Auth Required |
|--------|-----------------------|--------------------------|---------------|
| POST   | `/api/auth/register`  | Register a new user      | No            |
| POST   | `/api/auth/login`     | Login, get JWT token     | No            |

### Users

| Method | Endpoint                | Description              | Roles         |
|--------|-------------------------|--------------------------|---------------|
| GET    | `/api/users/me`         | Get own profile          | Any auth      |
| PUT    | `/api/users/me/password`| Change own password      | Any auth      |
| GET    | `/api/users/`           | List all users           | Admin         |
| GET    | `/api/users/{id}`       | Get user by ID           | Admin         |
| PATCH  | `/api/users/{id}`       | Update user              | Admin         |
| DELETE | `/api/users/{id}`       | Delete user              | Admin         |

### Financial Records

| Method | Endpoint               | Description                        | Roles           |
|--------|------------------------|------------------------------------|-----------------|
| GET    | `/api/records/`        | List records (filtered, paginated) | Analyst, Admin  |
| GET    | `/api/records/{id}`    | Get single record                  | Analyst, Admin  |
| POST   | `/api/records/`        | Create record                      | Admin           |
| PUT    | `/api/records/{id}`    | Update record                      | Admin           |
| DELETE | `/api/records/{id}`    | Soft-delete record                 | Admin           |

**Query Parameters for `GET /api/records/`:**

| Parameter    | Type   | Description                         |
|--------------|--------|-------------------------------------|
| `page`       | int    | Page number (default: 1)            |
| `page_size`  | int    | Items per page (default: 20, max: 100) |
| `type`       | string | Filter by `income` or `expense`     |
| `category`   | string | Filter by category (partial match)  |
| `start_date` | date   | Filter records from this date       |
| `end_date`   | date   | Filter records up to this date      |
| `search`     | string | Search in description text          |

### Dashboard

| Method | Endpoint                 | Description              | Roles                    |
|--------|--------------------------|--------------------------|--------------------------|
| GET    | `/api/dashboard/summary` | Get aggregated summary   | Viewer, Analyst, Admin   |

**Response includes:**
- `total_income` — Sum of all income records
- `total_expenses` — Sum of all expense records
- `net_balance` — Income minus expenses
- `record_count` — Total active records
- `category_totals` — Net amount per category
- `monthly_trends` — Income, expense, net per month
- `recent_activity` — Last 10 records

### Health

| Method | Endpoint       | Description    | Auth Required |
|--------|----------------|----------------|---------------|
| GET    | `/api/health`  | Health check   | No            |

---

## Role-Based Access Control

The system enforces permissions through a reusable RBAC dependency (`require_roles`):

| Action                    | Viewer | Analyst | Admin |
|---------------------------|--------|---------|-------|
| View dashboard summary    | ✅     | ✅      | ✅    |
| View own profile          | ✅     | ✅      | ✅    |
| Change own password       | ✅     | ✅      | ✅    |
| List/view records         | ❌     | ✅      | ✅    |
| Create records            | ❌     | ❌      | ✅    |
| Update records            | ❌     | ❌      | ✅    |
| Delete records            | ❌     | ❌      | ✅    |
| Manage users              | ❌     | ❌      | ✅    |

---

## Running Tests

```bash
pytest -v
```

The test suite uses an **in-memory SQLite database** so no external setup is needed. Tests cover:

- ✅ Registration & login (validation, duplicates, wrong credentials)
- ✅ Role enforcement (viewer/analyst/admin boundaries)
- ✅ Financial record CRUD (create, read, update, soft-delete)
- ✅ Filtering (by type, date range, category)
- ✅ Pagination
- ✅ Dashboard aggregation accuracy
- ✅ Empty database edge case
- ✅ Input validation (negative amounts, missing fields, invalid emails)

---

## Design Decisions & Assumptions

### Architecture
- **Layered architecture**: Routers → Services → Models. This separates HTTP concerns from business logic and data access, improving testability and maintainability.
- **Dependency injection**: FastAPI's `Depends()` is used throughout for DB sessions, auth, and RBAC — making components loosely coupled and easily testable.

### Database
- **SQLite** was chosen for simplicity and zero-config setup. The SQLAlchemy ORM makes it trivial to swap to PostgreSQL or MySQL by changing `DATABASE_URL`.
- **Soft delete** for financial records preserves audit trails — deleted records are flagged but remain in the database.

### Authentication
- **JWT bearer tokens** are used for stateless authentication. Tokens expire after 60 minutes (configurable).
- **bcrypt** for password hashing with automatic salt generation.
- Passwords must be at least 8 characters.

### Access Control
- Implemented via a **dependency factory** (`require_roles`) rather than middleware, giving fine-grained per-endpoint control.
- A deactivated user receives a `403 Forbidden` even with a valid token.

### Validation
- All input is validated by **Pydantic v2** schemas before reaching service logic.
- Amounts must be positive; emails are validated; string lengths are bounded.
- Consistent JSON error responses with appropriate HTTP status codes (400, 401, 403, 404, 409, 422, 500).

### Seeding
- The seed script runs **once** on startup if the database is empty (idempotent).
- Uses a fixed random seed (42) for reproducible demo data.

### Tradeoffs
- SQLite's `strftime` is used for monthly grouping — this would need adjustment for PostgreSQL (`DATE_TRUNC`).
- Rate limiting is applied globally; per-user limits would require additional token inspection.
- The admin can assign any role during registration for simplicity; in production, self-registration should default to `viewer` only.

---

## Optional Enhancements Included

| Enhancement             | Status      |
|-------------------------|-------------|
| JWT Authentication      | ✅ Included |
| Pagination              | ✅ Included |
| Search support          | ✅ Included |
| Soft delete             | ✅ Included |
| Rate limiting           | ✅ Included |
| Unit/integration tests  | ✅ Included |
| API documentation       | ✅ Auto (Swagger + ReDoc) |
| Password change         | ✅ Included |
| User deactivation       | ✅ Included |
| Global error handler    | ✅ Included |
| CORS configuration      | ✅ Included |

---

## License

This project was built as an assignment submission. Feel free to use and adapt.
