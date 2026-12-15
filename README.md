# Peerfolio

Student Portfolio Feedback Platform - a web application where students publish links to their projects and receive feedback from peers.

## Project Structure

```
peerfolio/
├── frontend/           # HTML, CSS, JS files
│   ├── assets/        # Images, fonts
│   ├── css/           # Stylesheets
│   ├── js/            # JavaScript modules
│   └── *.html         # Pages
├── backend/            # FastAPI application and PostgreSQL database layer
├── docs/               # Documentation
└── README.md
```

## Pages

| Page | Description |
|------|-------------|
| `index.html` | Explore projects with search and filter |
| `login.html` | User login |
| `register.html` | User registration |
| `my-projects.html` | User's own projects (CRUD) |
| `project-form.html` | Create/edit project |
| `project.html` | Project details and feedback |
| `profile.html` | Signed-in user's account details and projects |
| `admin.html` | Admin dashboard for users, projects, feedback and counts |

Explore and project details are public. Registration, login and public project
list/detail requests do not require a token. Creating, editing or deleting a
project, viewing a user's own projects/profile, and posting or managing feedback
require a signed-in account. Project owners can edit/delete their projects and
mark feedback addressed; feedback authors can edit/delete their own feedback.
The admin dashboard and its destructive actions require the configured admin
account. The shared header is rendered by `frontend/js/shell.js` and provides
Explore, Create Project, My Projects, Profile, Admin Panel (admins), login/logout
and the theme switch.

## Quick Start

### Configure the backend

From the repository root, create a virtual environment and install the backend dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env
```

Edit `.env` and set `DATABASE_URL` to the existing PostgreSQL database and `JWT_SECRET_KEY` to a long, random secret. Keep `.env` private and out of version control. The backend requires both values and will not start without them.

Set `ADMIN_EMAIL` to the email address of the account that should have admin
access. The account must register with that email; comparison is case-insensitive.
Leave it empty to disable admin access. Registration for the configured admin
email is blocked when `ADMIN_EMAIL` is set, so register that account before
configuring the value (or provision it through your existing trusted process).

The PostgreSQL database and tables must already exist. Do not run migrations for a database that has already been initialized.

Start the API from the repository root:

```bash
cd backend
../.venv/bin/uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000` to use the frontend and API together. The API is under `/api`; interactive API documentation is at `http://127.0.0.1:8000/docs`. Use `Ctrl+C` to stop the server.

### Frontend preview

To preview the frontend locally:

```bash
cd frontend
python3 -m http.server 8080
```

Then open http://localhost:8080 in your browser. This serves static files only; it does not connect to the backend.

### Mock Data

The `index.html` page uses mock data for preview. To switch to real API:

1. Open `frontend/index.html`
2. Change `USE_MOCK_DATA = true` to `USE_MOCK_DATA = false`.

To use real backend data, run FastAPI as described above and open `http://127.0.0.1:8000`. For static preview, set `USE_MOCK_DATA` to `true` in `frontend/index.html`.

## Tech Stack

- **Frontend**: HTML, CSS, Vanilla JavaScript
- **Backend**: Python, FastAPI, SQLAlchemy 2.x
- **Database**: PostgreSQL
- **Migrations**: Alembic

## Backend & Database Setup

Create a virtual environment from the repository root and install the backend dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

The requirements include FastAPI, Uvicorn, SQLAlchemy 2.x, Alembic, `psycopg[binary]` (psycopg 3), PyJWT, Argon2, email-validator, and `python-dotenv`. `backend/app/database.py` loads the root `.env` and normalizes supported PostgreSQL URL schemes for psycopg 3.

## Database Migrations (Alembic)

Run Alembic commands from `backend/` with the virtual environment active and `DATABASE_URL` configured:

```bash
cd backend
alembic current
alembic heads
alembic upgrade head
alembic downgrade -1
```

Apply `alembic upgrade head` once to each database instance that needs the schema. `alembic downgrade -1` reverts one migration and can remove the initial schema. When models change, create a migration and review it before applying:

```bash
alembic revision --autogenerate -m "describe the schema change"
```

Run `pytest` against a separate test database or database branch. Do not point destructive test setup at a database containing demo data.

## Database Schema Overview

The initial migration creates three tables. All primary keys are integer IDs; timestamps use timezone-aware `TIMESTAMPTZ` and default to `now()`.

| Table | Columns and constraints |
|---|---|
| `users` | `id` INTEGER primary key; `name` VARCHAR(100) NOT NULL; `email` VARCHAR(254) NOT NULL and unique (`uq_users_email`); `password_hash` TEXT NOT NULL; `created_at` TIMESTAMPTZ NOT NULL DEFAULT `now()`. |
| `projects` | `id` INTEGER primary key; `owner_id` INTEGER NOT NULL references `users.id` with `ON DELETE RESTRICT`; `title` VARCHAR(120) NOT NULL; `description` TEXT NOT NULL; `project_url` TEXT NOT NULL; `category` VARCHAR(50) NOT NULL; `created_at` and `updated_at` TIMESTAMPTZ NOT NULL DEFAULT `now()`. Checks enforce trimmed title length 3–120 (`ck_projects_title_len`), trimmed description length 10–2000 (`ck_projects_desc_len`), URL length at most 2048 and an HTTP(S) scheme (`ck_projects_url_scheme_len`), and an allowed category (`ck_projects_category_allowed`). |
| `feedback` | `id` INTEGER primary key; `project_id` INTEGER NOT NULL references `projects.id` with `ON DELETE CASCADE`; `author_id` INTEGER NOT NULL references `users.id` with `ON DELETE RESTRICT`; `content` TEXT NOT NULL; `is_addressed` BOOLEAN NOT NULL DEFAULT `false`; `created_at` and `updated_at` TIMESTAMPTZ NOT NULL DEFAULT `now()`. Check `ck_feedback_content_len` enforces trimmed content length 1–1000. |

Relationships are `users` 1:N `projects`, `users` 1:N `feedback`, and `projects` 1:N `feedback`. The indexed foreign keys are `ix_projects_owner_id`, `ix_feedback_project_id`, and `ix_feedback_author_id`; deleting a project cascades to its feedback rows.

Project categories are `web`, `mobile`, `ai-ml`, `systems`, `design`, and `other`. `author_name` is obtained by joining feedback to `users`, and `feedback_count` is computed with an aggregate query rather than stored in a column. Email normalization and the one-way `is_addressed` transition are service-layer rules.

## Team

- Nuramir - Backend
- Madina - Frontend
# peerfolio
