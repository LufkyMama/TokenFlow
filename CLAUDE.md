# TokenFlow — instructions for Claude Code

Owner-led project. The owner implements product modules M01–M08 personally, one at a time.
Source documents: `TOKENFLOW_PLAN.md` (master plan), `TOKENFLOW_SETUP_PROMPT.md` (Phase 0),
`docs/progress/STATUS.md` (current status and evidence). Do not edit the two owner documents.

## Module gate (persistent)

- No product work (M01–M08, the technical spike, shared contracts, business schemas/endpoints/UI)
  unless the owner names **one** module or task and approves its scope in the current session.
- No autonomous progression: after finishing an approved task, report and stop. Never start the
  next module, phase or spike on your own, even if the current one succeeds.
- Outside an explicitly authorized scope, work is **plan/read-only**: explain, review, propose;
  do not create or modify files.
- Never change shared contracts (`docs/contracts/`, cross-module schemas, API shapes, error codes)
  without explicit owner approval.
- A missing dependency on another module → stop, document it, ask. Never silently implement a
  second module. Test doubles only inside tests and clearly labeled.
- An explicit owner task may supersede these defaults only for the scope it names.

## Evidence

- Tests and evidence are mandatory. Run relevant checks and record the actual commands and
  results; never fabricate pass counts. Unrun checks are `NOT_RUN`, failures are reported as such.
- Status values: NOT_STARTED, DESIGN_REVIEW, CONTRACT_DEFINED, IN_PROGRESS, TESTED_LOCAL,
  OWNER_ACCEPTED, BLOCKED, DEFERRED. `CONTRACT_DEFINED` is not done.

## Hard limits

- No live LLM/provider calls, API keys, paid services or subscription-CLI automation without
  explicit owner authorization (key + spending cap).
- No commit, push, merge, PR, deployment or destructive command unless the owner asks.
  A proposed commit message is fine.
- No new dependencies without stating why; LangGraph/LiteLLM/tiktoken only after the spike.
- Do not copy ChargePilot/AgentOrchestrator code, runtime DBs, configs or secrets.
- This is a local-only scaffold; never present it as production-ready.

## Stack and commands

Backend (`backend/`, Python 3.12, uv): FastAPI, Pydantic v2, SQLAlchemy 2 async + aiosqlite,
Alembic, structlog; pytest + pytest-asyncio, Ruff, Pyright.

```
uv sync --locked; uv run ruff check .; uv run ruff format --check .; uv run pyright; uv run pytest -q
```

Frontend (`frontend/`, Next.js App Router, TypeScript, Tailwind, pnpm):

```
pnpm install --frozen-lockfile; pnpm lint; pnpm typecheck; pnpm build
```

Package layout in `backend/app/`: `core` (settings), `api`, `infrastructure` (DB), `observability`,
and empty packages `domain`, `agents`, `orchestration`, `gateway`, `finops`, `policies` reserved
for module work.
