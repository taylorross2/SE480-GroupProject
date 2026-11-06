# Backend

## Status and technologies

Initial setup. Planned stack: Python, FastAPI, PostgreSQL, SQLAlchemy, and database migrations. No installation or startup commands have been verified yet.

## Planned responsibilities

- Register users, verify email ownership, and authenticate requests.
- Store users and listings in PostgreSQL.
- Validate listing fields and uploaded photos.
- Enforce ownership when editing, deleting, or marking a listing sold.
- Search and filter active listings.
- Store listing reports and enforce moderator permissions.

New accounts must receive the regular user role. Moderator access must be assigned through a trusted backend operation, never selected in the registration form.

## Local setup documentation to add

- Supported Python and PostgreSQL versions.
- Dependency installation commands and the chosen dependency manager.
- Required environment variable names, documented in an `.env.example` containing placeholders only.
- Instructions to create a local database and apply migrations.
- The application startup command, API documentation location, and test command.
- How to configure email delivery or a development email-testing service.

## Frontend integration agreement

Before implementing an endpoint, agree on its method, URL, request format, field names, response, and failure behavior. Confirm whether a page uses a standard HTML form, JavaScript requests, or both.

## Testing priorities

- Valid registration and rejection of invalid or duplicate email addresses.
- Unverified accounts cannot perform actions that require verification.
- A user cannot modify another user's listing by changing its ID.
- Regular users cannot perform moderator actions.
- Valid listings persist, and invalid input or uploads are rejected.
- Sold or removed listings do not appear in available-item results.
