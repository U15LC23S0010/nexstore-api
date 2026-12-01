NexStore API

NexStore API is the Django REST Framework backend for the NexStore Warehouse Management System. It provides authentication, role-based access control, warehouse and pallet operations, shuttle information, and dashboard data.

Technology Stack

- Python 3.12.5
- Django 6.1.3
- Django REST Framework
- SQLite (local development)
- PostgreSQL (hosted deployment)
- JWT authentication

Local Setup

1. Clone the Repository

git clone https://github.com/U15LC23S0010/nexstore-api.git
cd nexstore-api

2. Create and Activate a Virtual Environment

For Windows PowerShell:

python -m venv .venv
.\.venv\Scripts\Activate.ps1

3. Install Dependencies

pip install -r requirements.txt

4. Configure Environment Variables

SQLite is used by default for local development.

For Windows PowerShell:

$env:SECRET_KEY = "your-local-secret-key"
$env:DEBUG = "True"

To use a custom SQLite database file:

$env:SQLITE_PATH = "C:\path\to\nexstore.sqlite3"

For hosted deployment, configure:

- "SECRET_KEY" – A secure, private Django secret key.
- "DEBUG=False" – Disable debug mode in production.
- "DATABASE_URL" – PostgreSQL connection URL.

The application defaults "DEBUG" to "False".

Important: Never commit actual secret keys, passwords, or database credentials to the repository.

5. Set Up the Database

Apply database migrations:

python manage.py migrate --noinput

Initialize warehouse and shuttle data:

python manage.py seed_warehouse
python manage.py seed_shuttle

Create sample occupancy history:

python manage.py seed_occupancy_history

This creates sample occupancy records for the previous six days. Today's occupancy is based on the actual stored pallet data.

6. Create Demo Users

Configure the following environment variables:

- "EVAL_ADMIN_USERNAME"
- "EVAL_ADMIN_PASSWORD"
- "EVAL_AUDITOR_USERNAME"
- "EVAL_AUDITOR_PASSWORD"
- "EVAL_TECHNICIAN_USERNAME"
- "EVAL_TECHNICIAN_PASSWORD"

Example for Windows PowerShell:

$env:EVAL_ADMIN_USERNAME = "demo_admin"
$env:EVAL_ADMIN_PASSWORD = "your-admin-password"

$env:EVAL_AUDITOR_USERNAME = "demo_auditor"
$env:EVAL_AUDITOR_PASSWORD = "your-auditor-password"

$env:EVAL_TECHNICIAN_USERNAME = "demo_technician"
$env:EVAL_TECHNICIAN_PASSWORD = "your-technician-password"

Run the demo-user seed command:

python manage.py seed_demo_users

This command creates or updates the three demo accounts with their assigned roles. All six environment variables are required. Use distinct passwords for each account.

7. Start the Backend

python manage.py runserver 127.0.0.1:8000 --noreload

The backend will be available at:

- Health check: "http://127.0.0.1:8000/health/"
- API base URL: "http://127.0.0.1:8000/api/"

Main API Endpoints

Endpoint| Method| Purpose
"/api/auth/token/"| POST| User login
"/api/auth/token/refresh/"| POST| Refresh access token
"/api/accounts/users/"| GET, POST| List and create users
"/api/accounts/users/{id}/"| DELETE| Deactivate a user
"/api/accounts/users/{id}/reset-password/"| POST| Reset password
"/api/warehouse/locations/"| GET| Retrieve warehouse locations
"/api/warehouse/pallets/"| GET| Retrieve stored pallets
"/api/warehouse/pallets/load/"| POST| Load a pallet
"/api/warehouse/pallets/{id}/unload/"| POST| Unload a pallet
"/api/shuttle/shuttles/"| GET| Retrieve shuttle information
"/api/dashboard/summary/"| GET| Retrieve occupancy summary
"/api/dashboard/history/"| GET| Retrieve occupancy history

Authentication

Protected API endpoints require a valid JWT access token.

Include the token in the request header:

Authorization: Bearer <access_token>

The API provides token generation and refresh endpoints.

User Roles

Role| Permissions
Admin| Manages users and performs warehouse operations.
Auditor| Views warehouse information and dashboard data.
Technician| Loads and unloads pallets and views warehouse information.

The backend validates user permissions before allowing restricted operations.

Database

The application uses SQLite by default for local development and supports PostgreSQL for hosted deployment through the "DATABASE_URL" environment variable.

Django migrations manage database schema changes.

The warehouse seed command initializes a 5 × 5 grid containing 25 locations:

- A1 is reserved as the transfer point.
- The remaining 24 locations are available for pallet storage.
- Each storage location can contain one pallet.

Additional Notes

- Occupancy history includes sample records for the previous six days. Today's occupancy is based on the stored pallet data.
- Shuttle information, including its identifier, status, and battery percentage, is stored in the database.
- Physical shuttle hardware integration and movement simulation are not included.
- Pallet transfers are completed immediately in the application.
- Demo-user creation requires all six "EVAL_*" environment variables.