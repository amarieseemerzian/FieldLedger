# FieldLedger

A full-stack job-site cost tracker for contractors: create job sites, log expenses against each one, and see running cost totals per site and per category. Keep a directory of the workers, clients, and vendors involved, assign them to job sites, and see what was paid to each person.

**Stack:** Python · FastAPI · SQLAlchemy 2 · Alembic · SQL Server (Docker) · React · TypeScript · Vite

## Architecture

```
React (Vite, :5173)  ──/api──►  FastAPI (:8000)  ──SQLAlchemy/pyodbc──►  SQL Server (Docker, :1433)
```

- `backend/` — REST API with typed request/response validation (Pydantic), ORM models, and versioned schema migrations (Alembic).
- `frontend/` — React + TypeScript single-page app. In dev, Vite proxies `/api` to the backend.
- `docker-compose.yml` — local SQL Server 2022 instance.

## Prerequisites

- Docker Desktop
- Python 3.12+
- Node.js 20+
- [ODBC Driver 18 for SQL Server](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server)

## Getting started

**1. Start the database**

Copy `.env.example` to `.env` and set `MSSQL_SA_PASSWORD` to a password of your own. Use at least 8 letters and digits, with both upper and lower case. `.env` is gitignored, so the password never gets committed.

```bash
copy .env.example .env          # macOS/Linux: cp .env.example .env
docker compose up -d db
docker compose exec db bash -c '/opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P "$MSSQL_SA_PASSWORD" -C -Q "CREATE DATABASE fieldledger; CREATE DATABASE fieldledger_test;"'
```

**2. Run the backend**

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # macOS/Linux: cp .env.example .env
#   then put the same password from the root .env into DATABASE_URL
alembic upgrade head
uvicorn app.main:app --reload
```

Interactive API docs: http://localhost:8000/docs

**3. Run the frontend**

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## API

| Method | Path                    | Description                     |
| ------ | ----------------------- | ------------------------------- |
| GET    | `/api/health`           | Health check                    |
| GET    | `/api/job-sites`        | List job sites with cost totals (`?status=active` or `?status=completed`) |
| GET    | `/api/job-sites/{id}`   | Get one job site                |
| POST   | `/api/job-sites`        | Create a job site (names are unique) |
| PUT    | `/api/job-sites/{id}`   | Update a job site / mark it completed |
| DELETE | `/api/job-sites/{id}`   | Delete a job site (only if it has no expenses) |
| GET    | `/api/job-sites/{id}/people` | People on a job site, with their role and what was paid to them there |
| PUT    | `/api/job-sites/{id}/people` | Add a person to a job site, or change their role (`{"person_id", "role"}`) |
| DELETE | `/api/job-sites/{id}/people/{person_id}` | Remove a person from a job site |
| GET    | `/api/people`           | List workers, clients, and vendors with total paid and their sites (`?kind=`, `?job_site_id=`) |
| GET    | `/api/people/{id}`      | Get one person                  |
| POST   | `/api/people`           | Add a person (`kind` is `worker`, `client`, or `vendor`) |
| PUT    | `/api/people/{id}`      | Update a person                 |
| DELETE | `/api/people/{id}`      | Delete a person (only if no expenses are linked to them) |
| GET    | `/api/entries`          | List expenses (`?job_site_id=`, `?person_id=`, `?category=`, `?limit=`, `?offset=`) |
| GET    | `/api/entries/summary`  | Totals per category (`?job_site_id=`) |
| GET    | `/api/entries/{id}`     | Get one entry                   |
| POST   | `/api/entries`          | Log an expense against a job site, optionally paid to a person (`person_id`) |
| PUT    | `/api/entries/{id}`     | Update an entry                 |
| DELETE | `/api/entries/{id}`     | Delete an entry                 |

## Tests

```bash
cd backend
pytest
```

Tests run against the separate `fieldledger_test` database.

## Database migrations

After changing `backend/app/models.py`:

```bash
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
```
