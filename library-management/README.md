# Library Management System (LMS)

A small Flask REST API for tracking books, members, and loans. Data is stored
**in memory** (plain Python objects, no database) and is reset every time the
app restarts — this project is meant to run before you've covered databases.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

The API runs at `http://127.0.0.1:5000`.

## Web UI

Open `http://127.0.0.1:5000/` in a browser for a basic HTML front end (plain
forms and tables, no JavaScript) to add/delete books and members, and check
books in/out:

| Page | Path |
|---|---|
| Home | `/` |
| Books | `/ui/books` |
| Members | `/ui/members` |
| Loans | `/ui/loans` |

This UI is separate from the JSON API below — it's there so you can see the
app working without a REST client, and calls the same in-memory store.

## Entities

- **Book**: `id, title, author, isbn, total_copies, available_copies`
- **Member**: `id, name, email, membership_date`
- **Loan**: `id, book_id, member_id, loan_date, due_date, return_date, renewal_count, reminded`

## JSON API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/books` | List all books |
| POST | `/books` | Create a book |
| GET | `/books/<id>` | Get one book |
| PUT | `/books/<id>` | Update a book |
| DELETE | `/books/<id>` | Delete a book |
| GET | `/members` | List all members |
| POST | `/members` | Create a member |
| GET | `/members/<id>` | Get one member |
| PUT | `/members/<id>` | Update a member |
| DELETE | `/members/<id>` | Delete a member |
| POST | `/loans` | Check out a book (`book_id`, `member_id`). Returns `400` if either id is missing or not an integer, `404` if the book or member does not exist, `409` if no copies are available or the remaining copies are reserved for other members. A member's own reservation is marked fulfilled on check-out. |
| PUT | `/loans/<id>/return` | Return a loaned book |
| PUT | `/loans/<id>/renew` | Renew a loan, extending the due date by 14 days. Returns `404` if the loan does not exist, `400` if it is already returned, and `409` if another member has an unfulfilled reservation on the book or the loan has already been renewed twice (`MAX_RENEWALS`). Loan JSON includes `renewal_count`. |
| PUT | `/loans/<id>/remind` | Send the member an overdue reminder (via `notification_service.send_notification`). Returns `404` if the loan (or its member) does not exist, `400` if the loan is returned, `409` if it is not overdue (no notification goes out in any of these cases). Otherwise `200` with the loan JSON plus `notified` (`true`/`false`). If the notification fails, the request returns `200`, `notified` is `false`, and `reminded` stays `false` so the reminder can be retried. |
| GET | `/loans?member_id=&book_id=` | Look up loans |

## Tests

```bash
pytest
```

`pytest` on its own runs the unit tests. The browser-based E2E tests are
skipped unless the app is running (see below).

## Prerequisites (Assignment 4)

- Python 3.11 or newer
- Docker Desktop (Windows/macOS) or Docker Engine (Linux); check with `docker --version`
- For the E2E tests, Playwright and Chromium:

```bash
pip install -r requirements-e2e.txt
python -m playwright install chromium
```

## Run with Docker

All commands are run from this `library-management/` folder.

```bash
# Build the image
docker build -t cisc327-a4 .

# Run it (the app listens on port 5000 inside the container, mapped to 5000 on your machine)
docker run --rm -p 5000:5000 cisc327-a4

# Stop it: press Ctrl+C in that terminal, or from another terminal
docker ps                     # find the container id
docker stop <container-id>
```

Then open `http://127.0.0.1:5000/` in a browser.

- **Exposed port:** 5000 (the app binds to `0.0.0.0:5000` inside the container).
- **Data does not persist.** The app stores everything in memory, so all books,
  members, and loans are gone once the container stops. Each `docker run`
  starts with an empty library.
- **macOS note:** if port 5000 is already taken (AirPlay Receiver uses it), turn
  off AirPlay Receiver in System Settings, or map another host port with
  `-p 5001:5000` and set `E2E_BASE_URL=http://127.0.0.1:5001` for the tests.

The image is also published on Docker Hub:

```bash
docker pull dhruvvdave/cisc327-a4:latest
docker run --rm -p 5000:5000 dhruvvdave/cisc327-a4:latest
```

## End-to-End (E2E) tests

The E2E tests in `tests/e2e/` use Playwright to drive a real Chromium browser
through the web UI over HTTP (they do not use Flask's `test_client()`). They
need the app to be running first, either locally or in Docker.

```bash
# Terminal 1: start the app (pick one)
python run.py
docker run --rm -p 5000:5000 cisc327-a4

# Terminal 2: run the E2E tests (--headed shows the browser)
python -m pytest tests/e2e -v --headed
```

| File | Owner | Scenarios |
|---|---|---|
| `tests/e2e/test_a4_dhruv.py` | Dhruv Dave | Check out and return a book (success); check-out refused when no copies are left (boundary) |
| `tests/e2e/test_a4_dhruv_books.py` | Dhruv Dave | Add a book then delete it (success); Add Book form rejects a missing title and 0 copies (error/boundary) |

Every test creates the books and members it needs with unique names, so the
tests do not depend on each other or on the order they run in. To target a
server on another address, set `E2E_BASE_URL` (default `http://127.0.0.1:5000`).

GitHub Actions runs the unit tests and, in a second job, builds the Docker
image, starts the container, and runs the E2E suite against it.
