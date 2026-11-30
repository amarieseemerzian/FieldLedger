# FieldLedger

A full-stack expense ledger: record entries, organize them by category, and see totals at a glance.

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

```bash
docker compose up -d db
docker compose exec db /opt/mssql-tools18/bin/sqlcmd -S localhost -U sa -P 'FieldLedger!Dev2026' -C \
  -Q "CREATE DATABASE fieldledger; CREATE DATABASE fieldledger_test;"
```

**2. Run the backend**

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # macOS/Linux: cp .env.example .env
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
| GET    | `/api/entries`          | List entries (`?category=`, `?limit=`, `?offset=`) |
| GET    | `/api/entries/summary`  | Totals and counts per category  |
| GET    | `/api/entries/{id}`     | Get one entry                   |
| POST   | `/api/entries`          | Create an entry                 |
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
