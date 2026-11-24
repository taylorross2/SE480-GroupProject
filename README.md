# Student Textbook & Item Exchange Marketplace

SE 480 group project: a web application for students at St. Cloud State University to find and sell used textbooks and other items on campus.

## Project status

Created a /health endpoint to test fastapi connection, set up db connection, created a model and db table for users.

## Planned core features

- Register with an SCSU student email and verify ownership through an emailed link.
- Log in and log out.
- Create, view, edit, and delete listings, including an item photo and price.
- Search and filter active listings by the agreed fields, such as course, category, and price.
- Allow sellers to manually mark their own listings as sold.
- Report inappropriate listings and allow a moderator to remove them.

## Scope boundaries

- Initial audience: SCSU students using `@go.stcloudstate.edu` email addresses.
- Email verification establishes mailbox access, not current enrollment status.
- Payments and physical item exchanges happen outside the application.
- Private DMs between seller and buyer if able.

## Technology choices

- Backend: Python and FastAPI.
- Database: PostgreSQL with SQLAlchemy.
- Frontend: HTML and CSS, with JavaScript where needed.

## Repository structure

- `backend/`: application logic, database access, migrations, and backend tests.
- `frontend/`: page templates, styles, scripts, and fixed visual assets.
- `README.md`: shared project information and contributor workflow.
- `.gitignore`: rules excluding secrets, dependencies, and generated local files.

See [backend instructions](backend/README.md) and [frontend instructions](frontend/README.md).

## Getting started

1. Clone this repository and open the project root.
2. Read the frontend and backend documentation.
3. Follow the relevant setup instructions once they have been implemented and tested.

Installation, database initialization, application startup, and test commands are not finalized yet. Add verified commands as those pieces are implemented.

## Contributors

Evan Smoley, Taylor Ross, Eric Simons, and Elijah Schneider.
