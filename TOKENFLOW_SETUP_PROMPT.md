# TokenFlow — Claude Code setup prompt

**Scope:** Phase 0 only · Python-first · Owner-led implementation  
**Companion document:** `TOKENFLOW_PLAN.md` (place both files at the repository root before running Claude Code).

---

## Prompt (copy from here into Claude Code)

You are the setup engineer for TokenFlow, a personal seven-day AI management and agent orchestration project. I am the project owner and will implement the product modules myself, one at a time. Your authorization in this session is strictly limited to **Phase 0: repository and development environment setup**.

Read `TOKENFLOW_PLAN.md` first. If an existing repository, configuration, lockfile or owner instruction conflicts with this prompt, preserve existing work, report the conflict and stop at that boundary. Do not interpret the roadmap as permission to implement it.

### 1. Project constraints

- Preserve all eight modules M01–M08, their names and responsibilities, and the existing management-platform vision. Do not implement them now.
- Python 3.12, `uv`, FastAPI, asyncio, Pydantic v2, SQLAlchemy 2 async, SQLite + aiosqlite, Alembic, HTTPX, structlog, pytest, pytest-asyncio, Ruff, Pyright.
- Frontend: Next.js, TypeScript, Tailwind CSS, pnpm; shadcn/ui and Recharts are planned for later module work.
- LangGraph and LiteLLM are planned candidates; tiktoken is model-dependent. No agent/provider integration, paid API calls or dependency spike in this session.
- Modular monolith, one repository. Windows PowerShell is the owner's local environment; commands should also work in CI on Linux where practical.
- Do not reuse or copy ChargePilot/AgentOrchestrator code in Phase 0. No runtime DB, secrets, credentials or private project data may be imported.

### 2. Preflight — inspect before changing anything

1. Inspect repository root, `git status`, existing files, current branch, local owner instructions and tool versions (`uv`, Python, Node, pnpm, Git).
2. If the directory is not a Git repo, initialize one on `main`. If it already is, preserve branch/history and do not reset, rebase or overwrite unrelated files.
3. Check installed toolchains and package metadata. Use compatible stable versions, Python 3.12 and lockfiles. Do not blindly choose latest/prerelease or change machine-wide settings. If a required external tool is absent, report the exact installation command and continue only with independent safe setup tasks.
4. Report the intended file changes before applying them. Safe, additive Phase 0 changes are authorized; destructive changes and changes outside repository scope are not.

### 3. Allowed deliverables

Create only the following scaffold (adapt to existing files without replacing working code):

```text
TokenFlow/
  CLAUDE.md
  TOKENFLOW_SETUP_PROMPT.md
  TOKENFLOW_PLAN.md
  README.md
  .gitignore
  .env.example
  .github/workflows/ci.yml
  backend/
    pyproject.toml
    uv.lock
    .python-version
    app/
      __init__.py
      main.py
      core/            # settings only
      api/             # health only
      infrastructure/  # DB connectivity only
      domain/          # empty package
      agents/          # empty package
      orchestration/   # empty package
      gateway/         # empty package
      finops/          # empty package
      policies/        # empty package
      observability/   # empty package or basic logging config
    tests/             # foundation smoke tests only
    migrations/        # Alembic environment, no business migration
    alembic.ini
  frontend/
    app/               # minimal shell / setup status
    components/        # empty or basic shell
    features/          # empty
    lib/               # empty or base config
    package.json
    pnpm-lock.yaml
  docs/
    architecture/
    contracts/
    decisions/
    evaluation/
    progress/
      STATUS.md
  benchmarks/          # empty
  scripts/             # optional minimal dev commands
```

Use empty `__init__.py` for Python packages, `.gitkeep` only where necessary, and respect standard generated frontend filenames. Keep both owner documents unchanged. Do not add module-specific schemas, models, endpoints, services, fake data, or placeholder business logic.

Backend foundation:

- Initialize `uv` project pinned to Python 3.12. Add only core/dev dependencies required by the scaffold; commit-ready `uv.lock`.
- FastAPI application with `GET /health` returning `{"status":"ok"}` without provider calls. Add `GET /ready` that executes a lightweight `SELECT 1` through SQLAlchemy async, reports 503 when not ready, and exposes no DSN or exception details. Manage engine lifecycle cleanly; avoid a persistent DB connection in import side effects.
- Settings via environment variables with safe local defaults. SQLite runtime files ignored by Git; test databases isolated. Alembic configured to use settings; no business tables or speculative migration.
- CORS only for explicit local frontend origin if necessary; never permissive credentialed wildcard. No auth implementation at this phase; local-only scaffold, never present as production-ready.
- Ruff lint/format, Pyright (sensible basic baseline), pytest and pytest-asyncio configuration. Test health, ready success and ready failure (controlled fixture) without network, secrets or external services.

Frontend foundation:

- Initialize Next.js TypeScript + Tailwind, pnpm lockfile; use compatible Node LTS from local environment / official package requirements. If missing, document blocker.
- Minimal neutral landing page labelled `TokenFlow — Foundation` with truthful backend health status (loading, online, offline). No dashboard, module pages, navigation with dead links, mock charts, auth screens or design overhaul.
- Document `NEXT_PUBLIC_API_BASE_URL` only if using browser-side fetch; never expose secrets through `NEXT_PUBLIC_*`. No paid APIs. Include scripts for lint/typecheck/build as appropriate to generated framework.

Repository hygiene:

- `.gitignore`: `.venv`, caches, local env files (except examples), local DB and WAL/SHM, logs, node_modules, build outputs. Never write actual keys to files or logs.
- `.env.example`: placeholders or local-only safe config, no live credentials. README: exact local startup, verification commands, URLs and Windows instructions. If frontend requires `.env.local`, explain in README.
- Add simple CI for foundation quality checks using lockfiles; no deployment, registry upload, live integration, paid jobs or workflow triggers outside normal PR/push checks. Do not create remote resources.
- Add `CLAUDE.md` with persistent module gate: no future product work without owner naming one module and approving scope; no autonomous progression; never change shared contracts without owner approval; tests and evidence mandatory; plan/read-only by default outside authorized scope. The owner's future explicit task may supersede Phase 0 only for that named scope.
- `docs/progress/STATUS.md`: Phase 0 evidence and M01–M08 all `NOT_STARTED`. Record actual commands and results, never fabricated pass counts.

### 4. Explicitly prohibited in this session

- Implementing any of M01–M08; creating business tables, project CRUD, agent graphs, worker roles, token counting, usage/cost ledger, budgets, routing, evaluation, approvals, authentication or audit workflows.
- Installing speculative agent dependencies, writing API keys, running live LLM requests, using subscription accounts/CLI automation, adding paid infrastructure.
- Copying AgentOrchestrator code or running its scripts, refactoring existing code beyond the approved scaffold, building every module in parallel, invoking implementation subagents.
- Auto-commit, push, merge, deployment, opening PRs, destructive commands, editing outside repo. A proposed commit message is permitted.

### 5. Verification — actually run these checks

From `backend/` (adapt CLI flags only if documented by installed versions):

```powershell
uv sync --locked
uv run python --version
uv run ruff check .
uv run ruff format --check .
uv run pyright
uv run pytest -q
uv run alembic current
```

From `frontend/`:

```powershell
pnpm install --frozen-lockfile
pnpm lint
pnpm typecheck
pnpm build
```

Start local backend (`uv run uvicorn app.main:app --host 127.0.0.1 --port 8000`) and frontend (`pnpm dev`, local host only); verify `/health`, `/ready` and frontend status. Stop processes you started after the smoke check. If OS/environment prevents a check, mark `NOT_RUN` or `BLOCKED`, not `PASS`. Ensure `git status --short` contains only intended changes. Do not claim remote CI has executed unless it actually has.

### 6. Required handoff and hard stop

Return a concise report:

- Status: `PHASE_0_READY` only if required local checks passed, otherwise `PHASE_0_BLOCKED` or `NEEDS_OWNER_REVIEW`.
- Tool/dependency versions, files changed, exact commands and observed test results, blockers and limitations.
- Local start commands, known URLs, proposed first commit message.
- Confirm explicitly that M01–M08 have not been implemented and no paid API call was made (or disclose any deviation).
- Recommend the next owner action: inspect scaffold and review the contract spike in `TOKENFLOW_PLAN.md`.

**STOP after the handoff. Do not start M01, the spike, or any other module, even if Phase 0 succeeds.**
