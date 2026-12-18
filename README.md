# Peerfolio — Student Portfolio Feedback

**Hosted:** https://peerfolio-yrxw.onrender.com/

A web app for students to publish project links and receive peer feedback. Topic #23 workflow: project owners can mark feedback addressed; only comment authors can edit or delete their comments. Project URLs are validated as HTTP(S) values; the backend never fetches or crawls them.

## Stack

- Frontend: HTML, CSS, vanilla JavaScript modules, Fetch API, `async`/`await`.
- Backend: Python, FastAPI, Pydantic v2, SQLAlchemy 2.x.
- Database and migrations: PostgreSQL and Alembic.
- Authentication: Argon2 password hashes and signed JWT bearer tokens.

## Architecture

```text
frontend/                 Static pages and JS API/auth/project/feedback modules
backend/app/main.py       FastAPI app, router registration, safe 500 handler, static mount
backend/app/routers/api.py HTTP endpoints and auth dependencies
backend/app/schemas/      Pydantic request validation, including project URL validation
backend/app/services/     Auth, project, feedback, and admin business/data operations
backend/app/models.py     SQLAlchemy entities and database constraints
backend/app/database.py   Main application engine and request-scoped sessions
backend/alembic/          Versioned PostgreSQL schema migrations
backend/tests/            API and authorization tests with isolated PostgreSQL setup
```

The main resource is a project. Its owner creates, reads, updates, and deletes it. Signed-in users can comment; only the comment author can edit/delete that comment, and only the project owner can mark it addressed. Admin endpoints require the configured admin email.

## Requirements

- Python 3.10 or newer.
- PostgreSQL database for the application.
- A second, separate PostgreSQL database for tests.

## Configure and install

Run from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
cp .env.example .env
```

Edit `.env` and set:

- `DATABASE_URL`: application PostgreSQL connection string.
- `TEST_DATABASE_URL`: separate disposable PostgreSQL database connection string. Never set it to the same host, port, and database as `DATABASE_URL`; test setup truncates its tables.
- `JWT_SECRET_KEY`: long random secret, private and never committed.
- `ADMIN_EMAIL`: optional email granted admin access. Registration for this email is reserved while configured, so provision/register that account before enabling this setting.

The example URLs use psycopg 3. For Neon, retain the provider's SSL query parameters. `.env` is ignored by Git; `.env.example` contains placeholders only.

## Apply application migrations

From the repository root, activate `.venv`, then:

```bash
cd backend
../.venv/bin/alembic upgrade head
```

This uses `DATABASE_URL`. Run it only when setting up/updating the application database. To inspect migration state:

```bash
../.venv/bin/alembic current
../.venv/bin/alembic heads
```

Do not run downgrade commands against a database containing data unless you have reviewed the migration and have a backup.

## Run the application

From `backend/`:

```bash
../.venv/bin/uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000>. The API is under `/api`; Swagger UI is at <http://127.0.0.1:8000/docs>. FastAPI serves the frontend on the same origin so relative API requests work. Stop with `Ctrl+C`.

For a frontend-only static preview (mock/demo behavior, no backend connection):

```bash
cd frontend
python3 -m http.server 8080
```

Open <http://127.0.0.1:8080>.

## Run backend tests

Ensure `.env` has a valid `TEST_DATABASE_URL` pointing to a separate PostgreSQL database and that `DATABASE_URL` is also set so the test fixture can reject a matching database identity. From the repository root:

```bash
../.venv/bin/python -m pip install -r backend/requirements.txt
cd backend
../.venv/bin/python -m pytest -q
```

The test fixture loads the root `.env` regardless of working directory, verifies that test and primary `(host, port, database)` identities differ, logs only the sanitized test host/database, runs `alembic upgrade head` against `TEST_DATABASE_URL`, and truncates test tables before each test. It never selects the primary URL for test migrations, sessions, or cleanup. Use only a disposable test database because its rows are cleared.

Tests cover registration/duplicate rejection and Argon2 hashing, JWT login and rejected credentials, missing/invalid/expired auth, project CRUD and database persistence, cross-user project/comment authorization, invalid project input, and addressed ownership rules. Run `pytest -v` for individual test names.

## Database model

The migration currently creates three tables:

- `users`: identity, normalized unique email, Argon2 password hash, creation timestamp.
- `projects`: owner foreign key, title, description, public HTTP(S) URL, category, timestamps, and database checks.
- `feedback`: project and author foreign keys, comment text, addressed flag, timestamps, and database checks.

Project categories are `web`, `mobile`, `ai-ml`, `systems`, `design`, and `other`. Deleting a project cascades to its feedback. User deletion is restricted when referenced by a project or feedback.

## Manual acceptance checks

In a browser, verify registration/login/logout, project create/read/update/delete, reload and backend-restart persistence, comment creation/edit/delete, owner-only addressed status, and rejected cross-user changes. Confirm the frontend uses the API rather than mock data during the real-data demonstration.

## Contribution Table

| Team Member | Primary Responsibility | Key Contributions |
|-------------|----------------------|-------------------|
| 260107104 Madina | Frontend, UI/UX design, frontend testing | HTML pages, CSS styling, responsive layout, JavaScript modules, forms, DOM manipulation, theme toggle, frontend testing |
| 260107024 Nuramir | Teamlead, Database, QA testing | SQLAlchemy models, Alembic migrations, NeonDB PostgreSQL setup, ERD, automated pytest suite, test database configuration, hosting, hand-testing |
| 200107090 Dastan | Backend development | FastAPI routers, services, authentication (JWT, Argon2), CRUD endpoints, ownership/role checks, API integration |
| 250107068 Bekayim | Documentation | README documentation, setup instructions, API documentation, architecture specification, contribution table, AI-use statement |

## AI Assistance Statement

This project was developed with the assistance of AI tools for the following purposes:

- **Architecture documentation**: The `docs/Peerfolio_TZ_Architecture.md` specification was drafted with AI assistance (Codex and Kiro) to structure the technical requirements, API contract, and database design according to the CSS 225 project guidelines.

- **README documentation**: Setup instructions, test descriptions, and API documentation were refined with AI assistance to ensure clarity and completeness.

- **Code review and debugging**: AI tools (Kiro, Codex) were used to review code snippets, suggest improvements for error handling, and help troubleshoot integration issues.

- **Learning and reference**: AI assistants provided explanations of FastAPI patterns, SQLAlchemy 2.x syntax, and Pydantic v2 validation patterns during development.

All AI-generated content was reviewed, tested, and modified by team members. Every contributor understands the codebase, can explain their contributions, and has verified that the application meets the project requirements. No sensitive data, passwords, or production credentials were shared with AI services.
