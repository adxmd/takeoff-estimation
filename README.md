# Blueprint Reader Takeoff MVP

Monorepo for a multi-page blueprint takeoff tool.

## Apps
- `frontend/`: React + Vite + Tailwind + Konva UI.
- `backend/`: FastAPI + OpenCV worker API.

## Infra
- `docker-compose.yml`: root orchestration for `db`, `db-init`, `backend`, and optional `frontend`.
- `infra/postgres/migrations/001_init.sql`: local Docker Postgres schema migration (auto-applied by `db-init`).
- `infra/supabase/migrations/001_init.sql`: Supabase schema + RLS/storage policies.

## Local Workflow (Recommended)
1. Start containerized backend + db:
   ```bash
   docker compose up --build db backend
   ```
   This automatically runs `db-init` once to create local tables before backend starts.
2. Run frontend locally for fastest iteration:
   ```bash
   cd frontend
   cp ../infra/env/frontend.env.example .env
   npm install
   npm run dev
   ```

## Optional: Frontend in Docker
```bash
docker compose --profile frontend up --build frontend
```

## Supabase Note
If you are using Supabase Postgres (not local docker Postgres), apply:
- `infra/supabase/migrations/001_init.sql`

See `docs/runbook.md` for full setup details.
