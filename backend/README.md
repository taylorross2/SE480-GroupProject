# Backend

The backend provides the marketplace API, input validation, email verification,
and database access.

These instructions are for developers running the backend locally on Windows.

## Current status

Implemented:

- FastAPI application and health endpoint.
- PostgreSQL connection and request-scoped database sessions.
- User and email-verification-token models.
- Alembic migrations for creating the database tables.
- Registration restricted to `@go.stcloudstate.edu` email addresses.
- Password hashing.
- Verification emails sent through Gmail SMTP.
- Email verification with expiration and single-use checks.
- Database row locking during verification.
- Duplicate-email conflict handling.

Not implemented yet:

- Login and authenticated requests.
- Resending verification emails.
- Marketplace listings and other marketplace features.

## Technologies

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy and Psycopg
- Alembic
- Pydantic and Pydantic Settings
- pwdlib with Argon2
- venv and pip

The pinned Python packages are listed in `requirements.txt`.

## Prerequisites

Before starting, install:

1. Python with pip.
2. PostgreSQL.
3. pgAdmin 4, if using the database setup instructions below.

Make sure the PostgreSQL server is running. Opening pgAdmin alone does not
start a stopped PostgreSQL server.

You also need Gmail SMTP credentials to send real verification emails.
Use a dedicated development sender account or approved team credentials.

The commands below assume the repository has already been cloned.

## 1. Create and activate a virtual environment

Open a PowerShell terminal in the repository root.

Create the environment once:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate the environment again whenever you open a new terminal for backend work.

Check the Python version:

```powershell
python --version
```

## 2. Install Python dependencies

From the repository root, with the environment active:

```powershell
cd backend
python -m pip install -r requirements.txt
```

The remaining backend commands should be run from `backend/`.

Installing the Python dependencies does not install the PostgreSQL server
or create the project's database.

## 3. Create a local database role and database

Each developer running their own backend needs access to a configured database.
Do not assume another developer's local database exists on your computer.

In pgAdmin:

1. Connect to your local PostgreSQL server using its administrator account,
   typically `postgres`.
2. Right-click Login/Group Roles -> Create -> Login/Group Role.
3. Set the role name to `marketplace_app`.
4. On the Definition tab, set a private password.
5. On the Privileges tab, enable login. Leave superuser, role-creation, and
   database-creation privileges disabled.
6. Save the role.
7. Right-click Databases -> Create -> Database. 
8. Set the database name to `scsu_marketplace`.
9. Set its owner to `marketplace_app` and save.

Do not manually create the application tables. Alembic will create them.

If you already created this role and database, do not recreate them.

The PostgreSQL role is the backend's database login. It is separate from
marketplace user accounts and moderator roles.

## 4. Configure environment variables

From `backend/`, copy the example file:

```powershell
Copy-Item .env.example .env
```

Only do this when creating your configuration for the first time. Do not
overwrite an existing `.env` containing your working settings.

Edit `backend/.env` and replace the placeholders. The settings are:

```dotenv
database_url="postgresql+psycopg://marketplace_app:YOUR_DATABASE_ROLE_PASSWORD@localhost:5432/scsu_marketplace"
smtp_username="YOUR_SENDER_ACCOUNT@gmail.com"
smtp_password="YOUR_GOOGLE_APP_PASSWORD"
```

Important:

- `database_url` must match your PostgreSQL role, password, host, port, and
  database name.
- The example assumes PostgreSQL runs on the same computer on port `5432`.
- URL-encode reserved characters in the database password when including it
  in the connection URL.
- `smtp_username` is the full Gmail address used to send verification emails.
- `smtp_password` is a Google app password, not your normal Google password.
- Never commit `.env`. Commit only `.env.example` with placeholders.

The current configuration reads `.env` relative to the terminal's working
directory. Run the backend and migrations from `backend/`.

### Gmail sender setup

For the sender account:

1. Enable Google 2-Step Verification.
2. Open https://myaccount.google.com/apppasswords.
3. Create an app password for the marketplace.
4. Store it privately as `smtp_password` in `.env`.

Some managed or specially protected Google accounts do not offer app passwords.
If the option is unavailable, contact the backend owner before changing the
email configuration.

The application currently uses SMTP port `587` with STARTTLS.

## 5. Apply the existing database migrations

With the environment active and the terminal in `backend/`:

```powershell
python -m alembic upgrade head
```

This applies the migrations already committed to the repository.

Check the installed revision:

```powershell
python -m alembic current
```

In pgAdmin, refresh the database tree. Under
Schemas -> public -> Tables, you should see:

- `users`
- `email_verification_tokens`
- `alembic_version`

Do not run `alembic init` or generate replacement migrations during initial
setup. The migration environment and table-creation migrations already exist.

After pulling future changes that contain migrations, run
`python -m alembic upgrade head` again.

## 6. Start the development server

From `backend/`, with the environment active:

```powershell
fastapi dev main.py
```

Open:

- Health endpoint: http://127.0.0.1:8000/health
- Interactive API documentation: http://127.0.0.1:8000/docs

The health endpoint should return:

```json
{"status": "ok"}
```

It confirms that the application responds. It does not check PostgreSQL
connectivity or email delivery.

## 7. Test registration and verification

Through `/docs`:

1. Submit `POST /auth/register` using an accessible SCSU student email address.
2. Expect `201` and a message instructing you to check your email.
3. Check the recipient's inbox and junk folder.
4. Submit the raw token from the email link to `POST /auth/verify-email`.
   Submit only the token value, not the entire URL or the database's token hash.
5. Expect `200` after successful verification.

Successful verification sets the user's `is_verified` and the token's
`been_used` to `true`.

Expected errors include:

- Duplicate registration: `409`.
- Invalid verification token: `400`.
- Expired or previously used token: `400`.
- Invalid request fields: `422`.

Use your own address or an address you have permission to test.
Do not print real verification tokens in application logs.

## Frontend integration

This backend does not serve the frontend pages.

Implemented API routes:

- `GET /health`
- `POST /auth/register`
- `POST /auth/verify-email`

The frontend pages have their own addresses, separate from these API routes.

Before connecting the frontend:

- Confirm its API base URL.
- Configure backend CORS for the actual frontend origin if necessary.
- Ensure `frontend_base_url` points to the running frontend.
- Confirm the frontend verification page sends the token to the backend.
- Coordinate mock-mode changes: login is not implemented yet.

`localhost` refers to the computer opening the link. Local verification links
are not automatically accessible to teammates on other computers.
