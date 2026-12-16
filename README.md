# TokenFlow

AI management & agent orchestration platform — personal MVP. **Current state: Phase 0 foundation
only** (local development scaffold; no product modules implemented; not production-ready).

See `TOKENFLOW_PLAN.md` for the plan and `docs/progress/STATUS.md` for verified status.

## Prerequisites

| Tool | Version used in Phase 0 | Install (Windows) |
|---|---|---|
| uv | 0.13.15 | `winget install --id astral-sh.uv --scope user` |
| Python | 3.12 (uv selects it via `backend/.python-version`) | `uv python install 3.12` if missing |
| Node.js | 26.x | https://nodejs.org |
| pnpm | 10.34.10 | `npm install -g pnpm@10` |

> Windows note: if `pnpm` fails with `Cannot find module ...\corepack\dist\pnpm.js`, stale corepack
> shims in `C:\Program Files\nodejs\` (`pnpm`, `pnpm.cmd`, `pnpm.ps1`, `pnpx*`) shadow the npm-installed
> pnpm. Delete them (admin) or run `%APPDATA%\npm\pnpm.cmd` directly.

## Backend (`backend/`)

```powershell
cd backend
uv sync --locked
uv run alembic current          # creates/opens backend/var/tokenflow.db (git-ignored); no migrations yet
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

- `GET http://127.0.0.1:8000/health` → `{"status":"ok"}`
- `GET http://127.0.0.1:8000/ready` → `{"status":"ready"}` (200) or `{"status":"unavailable"}` (503)

Configuration: environment variables prefixed `TOKENFLOW_` (or `backend/.env`); see `.env.example`.

Checks:

```powershell
uv run ruff check .
uv run ruff format --check .
uv run pyright
uv run pytest -q
```

## Frontend (`frontend/`)

```powershell
cd frontend
pnpm install --frozen-lockfile
pnpm dev                        # http://127.0.0.1:3000
```

The page shows backend health (Checking… / Online / Offline). By default it calls
`http://127.0.0.1:8000`; to change it create `frontend/.env.local` with
`NEXT_PUBLIC_API_BASE_URL=...` (public value — never put secrets in `NEXT_PUBLIC_*`).
If you change the frontend origin, also set `TOKENFLOW_CORS_ORIGINS` for the backend.

Checks: `pnpm lint`, `pnpm typecheck`, `pnpm build`.

## CI

`.github/workflows/ci.yml` runs the same backend and frontend checks on push to `main` and on PRs.
No deployment.

## Layout

```
backend/   FastAPI app (app/), tests/, Alembic migrations/
frontend/  Next.js app (app/, components/, features/, lib/)
docs/      architecture, contracts, decisions, evaluation, progress/STATUS.md
benchmarks/
```
