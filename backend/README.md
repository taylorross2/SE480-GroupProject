# Backend

The backend provides the Student Textbook and Item Exchange Marketplace API.

These instructions are for developers running the project locally on Windows
using PowerShell. Website visitors do not need to install these tools or
configure environment variables when using a deployed version.

## Implemented features

- Registration restricted to `@go.stcloudstate.edu` addresses.
- Password hashing with Argon2.
- Verification emails through Gmail SMTP.
- Expiring, single-use email verification tokens.
- Login with JWT access tokens.
- Authentication and verified-account checks.
- Listing creation, browsing, keyword search, and course filtering.
- Viewing your own listings, including sold listings.
- Ownership-protected listing editing and deletion.
- Manually marking listings as sold.
- Between 1 and 10 photos per listing.
- Photo upload, replacement, deletion, and authenticated viewing.

Reporting/moderation and resending verification emails are not included yet.
Private messaging is optional and is not part of the implemented features.

## Technologies

- Python and FastAPI
- PostgreSQL
- SQLAlchemy and Psycopg
- Alembic
- Pydantic and Pydantic Settings
- pwdlib with Argon2
- PyJWT
- Pillow and python-multipart
- venv and pip

Python package versions are recorded in `requirements.txt`.

## Prerequisites

Install:

1. Git and clone the team repository.
2. Python with pip.
3. PostgreSQL.
4. pgAdmin 4, if following the database setup instructions below.

Open the cloned repository in VS Code. The repository root is the folder
containing `backend/` and `frontend/`.

You also need:

- An accessible SCSU student email address to test registration.
- A Gmail sender account with an app password, or approved team SMTP credentials.

Each developer running the backend locally normally has their own database,
configuration, and uploaded photos. Pulling code from GitHub does not copy
another developer's database or uploads.

## 1. Create and activate a virtual environment

Open a PowerShell terminal in the repository root.

Check that Python is available:

```powershell
python --version
```

Create the virtual environment once:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate it again whenever you open a new terminal for backend work.

Do not commit `.venv` to Git.

If PowerShell blocks the activation script, you can instead open a Command
Prompt terminal and activate it from the repository root:

```bat
.venv\Scripts\activate.bat
```

## 2. Install dependencies

From the repository root, with the virtual environment active:

```powershell
cd backend
python -m pip install -r requirements.txt
```

Run the remaining backend commands from `backend/`.

Installing these packages does not install the PostgreSQL server or create
the project's database.

## 3. Create the PostgreSQL role and database

Make sure the PostgreSQL server is running. Opening pgAdmin does not start
a stopped PostgreSQL server.

In pgAdmin:

1. Connect to the local server using its administrator account, typically
   `postgres`.
2. Right-click **Login/Group Roles → Create → Login/Group Role**.
3. Set the name to `marketplace_app`.
4. On the Definition tab, set a private password.
5. On the Privileges tab, enable login. Leave superuser, role-creation,
   and database-creation privileges disabled.
6. Save the role.
7. Right-click **Databases → Create → Database**.
8. Set the database name to `scsu_marketplace`.
9. Set the owner to `marketplace_app`.
10. Save the database.

Skip this section if that role and database already exist.

Do not manually create the application tables. Alembic creates them.

The PostgreSQL role is the backend's database login. It is separate from
marketplace user accounts and moderator permissions.

## 4. Configure environment variables

From `backend/`, create your private configuration file:

```powershell
Copy-Item .env.example .env
```

Only run this when creating `.env` for the first time. Do not overwrite an
existing file containing working settings.

Your `backend/.env` needs these four required settings:

```dotenv
database_url="postgresql+psycopg://marketplace_app:YOUR_DATABASE_ROLE_PASSWORD@localhost:5432/scsu_marketplace"

smtp_username="YOUR_SENDER_ACCOUNT@gmail.com"
smtp_password="YOUR_GOOGLE_APP_PASSWORD"

jwt_secret_key="PASTE_YOUR_GENERATED_SECRET_HERE"
```

### Database URL

Replace the database password with the password assigned to `marketplace_app`.

The example assumes PostgreSQL runs on the same computer on port `5432`.
Adjust the host or port if your installation uses different values.

URL-encode reserved characters in the password when placing it in the URL.

### JWT secret

Generate a private secret:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output into `jwt_secret_key`.

Generate it once for your local environment, not on every startup. The secret
must contain at least 32 characters. Changing it invalidates existing login
tokens signed with the previous secret.

### Gmail SMTP

Use an approved development sender account.

If configuring your own sender:

1. Enable Google 2-Step Verification.
2. Visit https://myaccount.google.com/apppasswords.
3. Create an app password.
4. Put the sender's full Gmail address in `smtp_username`.
5. Put its app password in `smtp_password`.

Use an app password, not the account's normal password.

Some managed or specially protected Google accounts do not offer app passwords.
Contact the backend owner if this option is unavailable.

### Optional settings

These settings already have defaults in `config.py`:

```dotenv
email_verification_expire_minutes=1440
access_token_expire_minutes=60
smtp_host="smtp.gmail.com"
smtp_port=587
frontend_base_url="http://localhost:5500"
```

SMTP uses STARTTLS.

For consistency with the frontend startup instructions below, you can
optionally add this override:

```dotenv
frontend_base_url="http://127.0.0.1:5500"
```

This setting controls the address used in verification-email links. It does
not start the frontend server or configure CORS.

### Configuration safety

- Never commit `.env`, passwords, or real JWT secrets.
- Commit only `.env.example` containing placeholders.
- Run the backend and migrations from `backend/`, because `.env` is loaded
  relative to the terminal's working directory.
- Restart the backend after changing configuration.

## 5. Apply database migrations

With the environment active and the terminal in `backend/`:

```powershell
python -m alembic upgrade head
```

This applies the migrations already committed to the repository.

Check the database's migration revision:

```powershell
python -m alembic current
```

In pgAdmin, refresh the database tree. Under
**Schemas → public → Tables**, you should see:

- `users`
- `email_verification_tokens`
- `listings`
- `listing_photos`
- `alembic_version`

Do not run `alembic init`, generate replacement migrations, or use
`Base.metadata.create_all()` for initial setup.

After pulling changes containing new migrations, run:

```powershell
python -m alembic upgrade head
```

You do not need to generate a migration or rerun migrations simply because
you created, edited, or deleted application data.

If upgrading an older database stops because an existing listing has no
photo, contact the backend owner. Do not delete the database or modify
migration history to bypass the error.

## 6. Start the backend

From `backend/`, with the environment active:

```powershell
fastapi dev main.py
```

Leave this terminal running.

Open:

- Health endpoint: http://127.0.0.1:8000/health
- API documentation: http://127.0.0.1:8000/docs

The health response should be:

```json
{"status": "ok"}
```

This confirms that the application responds. It does not test database
connectivity or email delivery.

Stop the server with `Ctrl+C`.

## 7. Start the frontend

The backend does not serve the frontend pages.

Open a second terminal. Starting from the repository root:

```powershell
cd frontend
python -m http.server 5500 --bind 127.0.0.1
```

Leave this terminal running too.

Open:

http://127.0.0.1:5500/login.html

For real-backend testing, confirm:

- `USE_MOCK` is `false` in `frontend/auth.js`.
- `USE_MOCK` is `false` in `frontend/listings-api.js`.
- `API_BASE` in `auth.js` is `http://localhost:8000`.

The backend allows these frontend origins:

- `http://localhost:5500`
- `http://127.0.0.1:5500`

Other ports or hosts require an appropriate CORS configuration change.

`localhost` and `127.0.0.1` refer to the computer running the browser.
They do not connect a teammate to another developer's computer.

## 8. Test registration, verification, and login

Through the frontend:

1. Create an account using an accessible `@go.stcloudstate.edu` address.
2. Check the inbox and junk folder for the verification email.
3. With the frontend server running, open the verification link.
4. Confirm the verification page reports success.
5. Return to the login page and log in.
6. Confirm the browse page opens.

The registration password requirement is 6–64 characters.

Use your own address or an address you have permission to test.

You can also test through `/docs`:

1. Submit `POST /auth/register`.
2. Expect `201` and a message instructing you to check your email.
3. Submit the raw token from the email link to `POST /auth/verify-email`.
   Use only the token value, not the complete URL or its database hash.
4. Expect `200`.
5. Submit your email and password to `POST /auth/login`.
6. Copy the returned `access_token`.
7. Click **Authorize** in `/docs` and enter the access token.
8. Execute `GET /auth/me`.

Successful verification sets the user's `is_verified` and the verification
token's `been_used` to `true`.

Do not print passwords or real verification/login tokens in application logs.

## 9. Test listings

While logged in:

1. Create a test listing with a title, description, price, and photo.
2. Confirm it appears in Browse and My Listings.
3. Open it and confirm the photo loads.
4. Edit the listing and save.
5. Clear its course and confirm the old value is removed.
6. Replace its only photo.
7. Confirm removing its last remaining photo is rejected.
8. Mark the listing as sold.
9. Confirm it disappears from Browse but remains in My Listings.
10. Delete the test listing.

Where possible, use a second account to confirm that another user cannot
edit, delete, or change the photos of a listing they do not own.

### Photo rules

- Each listing requires between 1 and 10 photos.
- Accepted uploads are JPEG and PNG.
- Each file must be no larger than 5 MiB.
- Images over 20 million pixels are rejected.
- Accepted images are normalized to JPEG with a maximum dimension of
  1600 pixels.
- Photo access requires authentication.

Uploaded files are stored in `backend/uploads/listings/`, not in Git.
Database records store their filenames and associations.

Keep `backend/uploads/` ignored by Git. Do not remove that folder if you
want existing local listing photos to keep working.

## API overview

See `/docs` for request schemas and response details.

### Authentication

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Application health response |
| POST | `/auth/register` | Register an unverified account |
| POST | `/auth/verify-email` | Verify an email token |
| POST | `/auth/login` | Obtain a login token |
| GET | `/auth/me` | Get the authenticated user |

### Listings

All listing routes require a verified, authenticated account.

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/listings` | Browse available listings |
| GET | `/listings/mine` | View your listings, including sold items |
| GET | `/listings/{listing_id}` | View listing details |
| POST | `/listings` | Create a listing with photos |
| PATCH | `/listings/{listing_id}` | Edit your listing or mark it sold |
| DELETE | `/listings/{listing_id}` | Delete your listing |
| POST | `/listings/{listing_id}/photos` | Add photos |
| PUT | `/listings/{listing_id}/photos/{photo_id}` | Replace one photo |
| DELETE | `/listings/{listing_id}/photos/{photo_id}` | Delete one photo |
| GET | `/listings/{listing_id}/photos/{photo_id}` | View one photo |

### Authentication header

Authenticated requests use:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

The frontend stores the access token under the `token` key in
`sessionStorage`.

### Creating a listing

Creation uses `multipart/form-data`, not a JSON-only request.

The fields are:

- `data`: JSON text containing the listing details.
- `photos`: repeated file field containing 1–10 images.

Example value for `data`:

```json
{
  "title": "Software engineering textbook",
  "description": "Used textbook in good condition.",
  "price": "25.00",
  "course": "SE480"
}
```

When sending JavaScript `FormData`, do not manually set the `Content-Type`
header. The browser supplies the multipart boundary.

For adding photos, use the field `photos`. For replacing one photo, use
the singular field `file`.

Listing responses contain an ordered `photos` array. Each entry includes
its ID, position, and relative `photo_url`. Use the first entry as the
browse-page thumbnail.

Photo URLs require the bearer header. The frontend fetches the image as
a blob and uses an object URL to display it.

### Editing a listing

Editing uses a JSON request containing only the fields being changed.

To clear a course:

```json
{"course": null}
```

To mark an item sold:

```json
{"is_sold": true}
```

An omitted field remains unchanged. Deleting a listing returns `204`
without a JSON response body.

## Common errors

| Status | Typical meaning |
| --- | --- |
| 400 | Invalid/expired/used verification token or invalid photo |
| 401 | Missing, invalid, or expired login token; incorrect login credentials |
| 403 | Unverified account or insufficient permission |
| 404 | Listing or photo not found |
| 409 | Duplicate email or attempt to remove the last photo |
| 413 | Photo exceeds the file-size or pixel limit |
| 422 | Invalid request fields or invalid photo count |
| 503 | Email delivery or photo storage failed |

If registration returns `503` saying the account was created but the email
could not be sent, the account already exists. Retrying registration with
the same address will return `409`. Contact the backend owner; resend
verification is not implemented yet.

## Troubleshooting

### Missing configuration / Settings validation error

Check that:

- Your file is named `.env`, not `.env.txt`.
- It is inside `backend/`.
- All four required settings are present.
- The JWT secret is at least 32 characters long.
- You are running commands from `backend/`.

### Database connection refused

Check that PostgreSQL is running and that the URL has the correct host
and port.

### Database password authentication failed

Check the `marketplace_app` password and the database URL. This is the
PostgreSQL role password, not your marketplace login password.

### Missing table or column

Ensure your branch includes the current backend and run:

```powershell
python -m alembic upgrade head
```

### Frontend says it cannot reach the server

Check that:

- The backend is running on port `8000`.
- `API_BASE` points to that backend.
- The frontend runs through its HTTP server, not by double-clicking HTML.
- The frontend address matches an allowed CORS origin.

Use the browser developer tools Console and Network tabs to inspect errors.

### Verification link cannot open

Keep the frontend server running. Confirm `frontend_base_url` uses its
address and port.

A local link must be opened on the computer hosting the frontend. Tokens
must be verified against the database in which they were created.

### Login token is rejected

Log in again to obtain a fresh token. Existing tokens can stop working
after expiration or a JWT-secret change.

Ensure authentication mock mode is disabled.

### Photos are missing

Confirm the image files still exist in `backend/uploads/listings/`.
Copying database records alone does not copy the image files.

Photo requests also need the login token.

## Routine startup after initial setup

From the repository root, in the backend terminal:

```powershell
.\.venv\Scripts\Activate.ps1
cd backend
fastapi dev main.py
```

After pulling dependency or migration changes, first run from `backend/`:

```powershell
python -m pip install -r requirements.txt
python -m alembic upgrade head
```

In a second terminal, starting from the repository root:

```powershell
cd frontend
python -m http.server 5500 --bind 127.0.0.1
```

Open http://127.0.0.1:5500/login.html and keep both servers running.