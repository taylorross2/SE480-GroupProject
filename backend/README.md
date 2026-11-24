# Backend

The backend provides the marketplace API, server-side validation,
authorization, and database access.

## Current status

- Initial FastAPI setup is complete.
- Established database connection.
- Created user model.
- Set up Alembic and created users table.

## Technologies

- Python(3.12.3)
- FastAPI
- venv and pip for local environment and dependency management

## Local setup

Run the following commands from the repository root.

### 1. Create a virtual environment

Windows:

```powershell
python -m venv .venv
```

### 2. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Make sure venv is active before running.

### 3. Install dependencies

With the environment active:

```bash
cd backend
python -m pip install -r requirements.txt
```

### 4. Start the development server

From inside backend/:

```bash
fastapi dev main.py
```

## Manual verification

With the development server running:

1. Open http://127.0.0.1:8000/health.
2. Confirm the response is {"status":"ok"}.
3. Open http://127.0.0.1:8000/docs.
4. Execute GET /health and confirm HTTP status 200 and the expected response.

The health endpoint currently confirms only that the application responds.
It does not check database connectivity.

## Planned responsibilities

- Register users, verify email ownership, and authenticate requests.
- Store users and listings in PostgreSQL.
- Validate listing fields and uploaded photos.
- Enforce ownership when editing, deleting, or marking a listing sold.
- Search and filter active listings.
- Store listing reports and enforce moderator permissions.

New accounts must receive the regular user role.
Moderator access must be assigned through a trusted backend operation,
never selected in the registration form.

## Frontend integration

The frontend and backend communicate through HTTP requests.

Before implementing a feature, agree on:
- Endpoint URL and HTTP method.
- Request format and field names.
- Success response and HTTP status.
- Error responses and HTTP statuses.
- Authentication requirements.

Document the frontend's development address and configure CORS if the
frontend and backend run on different origins.

## Planned testing priorities

- Valid registration and rejection of invalid or duplicate email addresses.
- Unverified accounts cannot perform actions requiring verification.
- Users cannot modify another user's listing by changing its ID.
- Regular users cannot perform moderator actions.
- Valid listings persist, while invalid input and uploads are rejected.
- Sold or removed listings do not appear in available-item results.
