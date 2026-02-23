# Local Runbook

## 1. Environment Files
Backend env is loaded by Docker Compose from `infra/env/backend.env.example`.
Frontend local env:
```bash
cd frontend
cp ../infra/env/frontend.env.example .env
```

Populate backend Supabase values in `infra/env/backend.env.example`:
- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `SUPABASE_JWT_SECRET`
- `SUPABASE_BUCKET=blueprints`

## 2. Start Containerized DB + Backend
From repo root:
```bash
docker compose up --build db backend
```

Compose runs `db-init` automatically. It creates local schema tables before backend startup.

- Backend API: `http://localhost:8000`
- Healthcheck: `http://localhost:8000/health`
- Postgres: `localhost:5432`

## 3. Run Frontend Locally (Recommended)
```bash
cd frontend
npm install
npm run dev
```

## 4. Optional: Run Frontend in Docker
From repo root:
```bash
docker compose --profile frontend up --build frontend
```

## 5. Supabase Migration (Only if using Supabase DB)
Run `infra/supabase/migrations/001_init.sql` against your Supabase project database.

## 6. Test
Backend (local Python env):
```bash
cd backend
uv sync
uv run pytest
```

Frontend:
```bash
cd frontend
npm run test
```
