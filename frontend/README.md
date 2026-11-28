# Frontend

## Status and technologies

Initial setup. Planned technologies are HTML and CSS, with JavaScript where needed.

## Planned pages and behavior

- Registration, email-verification feedback, login, and logout.
- Browse and search active listings.
- View listing details and the agreed seller-contact option.
- Create and edit a listing with a photo.
- View the current user's listings and mark an item sold or delete it.
- Report a listing and provide moderator controls for authorized accounts.
- Possible private DMs if able.

## Working with the backend

- Agree on endpoint methods, URLs, field names, and request formats before connecting a page.
- Specify empty results, validation errors, unauthorized access, and successful submission behavior.

## Start frontend with

- python -m http.server 5500 --bind 127.0.0.1

## Local setup documentation to add

- How to start the application and open the pages locally.
- Whether pages require the FastAPI server and a populated development database.
- Any frontend dependencies and how to install them, if introduced.
- How to access safe test accounts and sample listings.

## Testing priorities

- Core tasks work on the agreed desktop and mobile browser/screen combinations.
- Form controls have clear labels and useful error messages.
- Empty searches, unavailable listings, and signed-out states display correctly.
- The page shows the result of a successful save or sold-status change.
- Core workflows work against the actual backend, not only sample page content.

Record tested browsers, screen sizes, and verified steps as development progresses.