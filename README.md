NexStore API

This repository contains the Django REST Framework backend for NexStore. It handles authentication, warehouse operations, pallet management, shuttle information, and dashboard data.

Technology Stack

- Python 3.12.5
- Django 6.1.3
- Django REST Framework
- SQLite (local development and evaluation)
- PostgreSQL (hosted deployment)
- JWT authentication

Local Setup

1. Clone the repository

git clone YOUR_BACKEND_REPOSITORY_URL
cd nexstore-api

2. Create a virtual environment

For Windows PowerShell:

python -m venv .venv
.\.venv\Scripts\Activate.ps1

3. Install dependencies

pip install -r requirements.txt

4. Set environment variables

SQLite is used by default. For local development, configure:

$env:SECRET_KEY = "your-local-secret-key"
$env:DEBUG = "True"

To use a custom SQLite database file:

$env:SQLITE_PATH = "C:\path\to\nexstore.sqlite3"

For hosted deployment, set a secure "SECRET_KEY", keep "DEBUG=False", and configure "DATABASE_URL" for PostgreSQL. "DEBUG" defaults to "False".

Do not commit actual passwords, secret keys, or database credentials.

5. Set up the database

Run migrations:

python manage.py migrate --noinput

Initialize warehouse and shuttle data:

python manage.py seed_warehouse
python manage.py seed_shuttle

Create sample occupancy history:

python manage.py seed_occupancy_history

This creates sample records for the previous six days. Today's occupancy is calculated from the actual stored pallets.

6. Create demo users

Set the following environment variables:

- "EVAL_ADMIN_USERNAME"
- "EVAL_ADMIN_PASSWORD"
- "EVAL_AUDITOR_USERNAME"
- "EVAL_AUDITOR_PASSWORD"
- "EVAL_TECHNICIAN_USERNAME"
- "EVAL_TECHNICIAN_PASSWORD"

Example for PowerShell:

$env:EVAL_ADMIN_USERNAME = "demo_admin"
$env:EVAL_ADMIN_PASSWORD = "your-admin-password"
$env:EVAL_AUDITOR_USERNAME = "demo_auditor"
$env:EVAL_AUDITOR_PASSWORD = "your-auditor-password"
$env:EVAL_TECHNICIAN_USERNAME = "demo_technician"
$env:EVAL_TECHNICIAN_PASSWORD = "your-technician-password"

Then run:

python manage.py seed_demo_users

This creates or updates the three demo accounts with their assigned roles. All six environment variables are required, and usernames and passwords must be different.

7. Start the backend

python manage.py runserver 127.0.0.1:8000 --noreload

- Health check: "http://127.0.0.1:8000/health/"
- API base URL: "http://127.0.0.1:8000/api/"

Main API Endpoints

Endpoint| Method| Purpose
"/api/auth/token/"| POST| User login
"/api/auth/token/refresh/"| POST| Refresh access token
"/api/accounts/users/"| GET, POST| List and create users
"/api/accounts/users/{id}/"| DELETE| Deactivate a user
"/api/accounts/users/{id}/reset-password/"| POST| Reset password
"/api/warehouse/locations/"| GET| Get warehouse locations
"/api/warehouse/pallets/"| GET| Get stored pallets
"/api/warehouse/pallets/load/"| POST| Load a pallet
"/api/warehouse/pallets/{id}/unload/"| POST| Unload a pallet
"/api/shuttle/shuttles/"| GET| Get shuttle information
"/api/dashboard/summary/"| GET| Get occupancy summary
"/api/dashboard/history/"| GET| Get occupancy history

Authentication

Protected API requests require a JWT access token:

Authorization: Bearer <access_token>

User Roles

- Admin: Manages users and performs warehouse operations.
- Auditor: Views warehouse information and dashboard data.
- Technician: Loads and unloads pallets and views warehouse information.

The backend checks user permissions before allowing restricted operations.

Database

The project uses SQLite by default for local development and evaluation. PostgreSQL is supported for hosted deployment through "DATABASE_URL".

Django migrations manage database changes. The warehouse seed command creates 25 locations in a 5 × 5 grid, with A1 reserved as a transfer point and the remaining 24 locations available for storage.

Additional Notes

- Occupancy history includes sample records for demonstration, while today's occupancy is based on stored pallets.
- Shuttle information is stored in the database; physical shuttle integration is not included.
- Demo-user creation requires all six "EVAL_*" environment variables.s