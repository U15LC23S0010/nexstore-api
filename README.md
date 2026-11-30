# NexStore API

Backend API for NexStore, a Warehouse Management System built with Django REST Framework.

## Technology Stack

- Python 3.12.5
- Django 6.1.3
- Django REST Framework
- SQLite for local development and evaluation
- PostgreSQL for hosted deployment
- JWT authentication

## Local Setup

### 1. Clone the repository

```bash
git clone YOUR_BACKEND_REPOSITORY_URL
cd nexstore-api
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

The application uses SQLite by default.

To specify a custom SQLite database location in PowerShell:

```powershell
$env:SQLITE_PATH = "C:\path\to\nexstore.sqlite3"
```

Set a Django secret key and enable local development settings:

```powershell
$env:SECRET_KEY = "your-local-secret-key"
$env:DEBUG = "True"
```

For hosted environments, use a secure secret key and set `DEBUG=False`.

Do not commit real secrets, database credentials, or passwords.

### 5. Apply database migrations

```bash
python manage.py migrate --noinput
```

### 6. Initialize warehouse and shuttle data

```bash
python manage.py seed_warehouse
python manage.py seed_shuttle
```

These commands initialize the warehouse locations and shuttle record.

### 7. Initialize occupancy history

```bash
python manage.py seed_occupancy_history
```

This command creates reproducible sample historical occupancy records for dashboard visualization. Today's snapshot is calculated from the current stored pallets.

### 8. Configure demo accounts

Set all six environment variables before running the demo-user command:

- `EVAL_ADMIN_USERNAME`
- `EVAL_ADMIN_PASSWORD`
- `EVAL_AUDITOR_USERNAME`
- `EVAL_AUDITOR_PASSWORD`
- `EVAL_TECHNICIAN_USERNAME`
- `EVAL_TECHNICIAN_PASSWORD`

Windows PowerShell example:

```powershell
$env:EVAL_ADMIN_USERNAME = "demo_admin"
$env:EVAL_ADMIN_PASSWORD = "your-admin-password"

$env:EVAL_AUDITOR_USERNAME = "demo_auditor"
$env:EVAL_AUDITOR_PASSWORD = "your-auditor-password"

$env:EVAL_TECHNICIAN_USERNAME = "demo_technician"
$env:EVAL_TECHNICIAN_PASSWORD = "your-technician-password"
```

Run:

```bash
python manage.py seed_demo_users
```

This command creates or updates the three demo accounts and assigns their respective roles. Running it again updates their passwords to the configured values.

Use secure, unique passwords. Never commit passwords to the repository.

### 9. Start the development server

```bash
python manage.py runserver 127.0.0.1:8000 --noreload
```

Health check:

`http://127.0.0.1:8000/health/`

API base URL:

`http://127.0.0.1:8000/api/`

## Main API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/auth/token/` | POST | Obtain JWT tokens |
| `/auth/token/refresh/` | POST | Refresh access token |
| `/accounts/users/` | GET, POST | List and create users |
| `/accounts/users/{id}/` | DELETE | Deactivate a user |
| `/accounts/users/{id}/reset-password/` | POST | Reset a user's password |
| `/warehouse/locations/` | GET | Retrieve warehouse locations |
| `/warehouse/pallets/` | GET | Retrieve stored pallets |
| `/warehouse/pallets/load/` | POST | Load a pallet |
| `/warehouse/pallets/{id}/unload/` | POST | Unload a pallet |
| `/shuttle/shuttles/` | GET | Retrieve shuttle information |
| `/dashboard/summary/` | GET | Retrieve occupancy summary |
| `/dashboard/history/` | GET | Retrieve seven-day occupancy history |

## Authentication

Protected endpoints require a valid JWT access token in the Authorization header:

```http
Authorization: Bearer <access_token>
```

## Role-Based Access

- **Admin:** User management and all warehouse operations.
- **Auditor:** Read-only access to warehouse information and dashboard.
- **Technician:** Load and unload pallets and view warehouse information.

Role restrictions are enforced by backend permissions.

## Database Configuration

- SQLite is used by default for local development and evaluation.
- `SQLITE_PATH` can specify a custom SQLite database file.
- PostgreSQL is supported for hosted deployment through `DATABASE_URL`.
- Django migrations manage database schema changes.

The local evaluation environment uses SQLite, while hosted deployment can use PostgreSQL. Database credentials must be provided through environment variables and must not be committed.

## Notes

- Warehouse locations are initialized using the seed command.
- The warehouse contains 25 locations, with A1 reserved as the transfer point and 24 storage locations.
- Occupancy history includes sample historical data for dashboard visualization.
- Shuttle information is stored in the database; no physical shuttle integration is required.
- Demo-user seeding requires all six `EVAL_*` environment variables.