# TokenFlow — status

Last updated: 2026-12-16 (Phase 0 setup by Claude Code).

## Summary

| Item | Status | Evidence |
|---|---|---|
| Phase 0 foundation | TESTED_LOCAL — awaiting owner review (`OWNER_ACCEPTED` pending) | Local checks below |
| Remote CI | NOT_RUN | Workflow written; never executed on GitHub (no remote configured) |
| Technical spike / contracts | NOT_STARTED | — |
| M01 Project Management | NOT_STARTED | — |
| M02 Agent Orchestration | NOT_STARTED | — |
| M03 Prompt Management | NOT_STARTED | — |
| M04 Token Intelligence | NOT_STARTED | — |
| M05 AI FinOps | NOT_STARTED | — |
| M06 Model Management | NOT_STARTED | — |
| M07 Evaluation | NOT_STARTED | — |
| M08 Governance | NOT_STARTED | — |

## Phase 0 environment (observed)

Windows 11, PowerShell 5.1. uv 0.13.15 · CPython 3.12.10 (via uv) · Node v26.7.0 · pnpm 10.34.10 ·
Git 2.51.2. Key locked packages: FastAPI 0.168.1, Pydantic 2.14.4, pydantic-settings 2.16.4,
SQLAlchemy 2.1.10, aiosqlite 0.22.1, Alembic 1.20.1, structlog 26.1.0, Uvicorn 0.57.0; dev: pytest
9.2.0, pytest-asyncio 1.5.0, HTTPX 0.29.0, Ruff 0.17.7, Pyright 1.1.414. Frontend: Next.js 16.5.2,
React 19.3.1, Tailwind CSS 4.3.3, TypeScript 5.9.3, ESLint 10.17.0.

Setup actions outside the repo (owner-approved in session): installed uv user-scope via winget;
installed pnpm 10 globally via npm. Not fixed: stale corepack `pnpm*`/`pnpx*` shims in
`C:\Program Files\nodejs\` that shadow the working pnpm (needs admin; see README).

## Phase 0 verification (actual results, 2026-12-16, local)

Backend (`backend/`):

| Command | Result |
|---|---|
| `uv sync --locked` | exit 0 |
| `uv run python --version` | Python 3.12.10 |
| `uv run ruff check .` | All checks passed |
| `uv run ruff format --check .` | 20 files already formatted |
| `uv run pyright` | 0 errors, 0 warnings |
| `uv run pytest -q` | 3 passed (health ok, ready ok, ready 503 without details) |
| `uv run alembic current` | exit 0, SQLiteImpl, no revisions (expected) |

Frontend (`frontend/`):

| Command | Result |
|---|---|
| `pnpm install --frozen-lockfile` | exit 0, lockfile up to date |
| `pnpm lint` | exit 0 |
| `pnpm typecheck` (`next typegen && tsc --noEmit`) | exit 0 |
| `pnpm build` | exit 0, `/` prerendered static |

Live smoke (processes started, then stopped):

| Check | Result |
|---|---|
| `GET http://127.0.0.1:8000/health` | 200 `{"status":"ok"}` |
| `GET http://127.0.0.1:8000/ready` | 200 `{"status":"ready"}` |
| CORS, Origin `http://127.0.0.1:3000` | `access-control-allow-origin` echoed |
| CORS, foreign origin | no allow-origin header |
| Frontend `http://127.0.0.1:3000/` in browser, backend up | "Backend health: Online" |
| Same page, backend stopped | "Backend health: Offline" |

## Known limitations

- Local-only scaffold; no auth, no business tables or migrations; not production-ready.
- SQLite connection pragmas (foreign keys, busy timeout, WAL) are not configured yet — to be
  decided with the first schema-owning module (plan §2).
- `frontend/AGENTS.md` is generated/re-added by `next dev` (Next.js 16); kept as framework output.
