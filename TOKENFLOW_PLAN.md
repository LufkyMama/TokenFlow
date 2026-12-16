# TokenFlow — Owner-led engineering master plan

**Version:** 0.2 · 16 December 2026 · Python-first  
**Target:** Seven-day personal MVP, 51 focused hours (planning estimate, not a delivery guarantee)  
**Authority:** Project owner writes product modules; Claude Code sets up Phase 0 and assists only within explicitly approved tasks.

## 1. Product vision and boundaries

TokenFlow is an AI Management & Agent Orchestration Platform, not merely a chatbot, LLM proxy or token dashboard. It manages projects, agent execution, prompt versions, model selection, token/financial budgets, evaluation and governance. A Supervisor uses structured LLM decisions to plan tasks, allocate resources, choose a permitted model and adapt to failures or budget pressure. Deterministic code retains final authority over safety, money, task transitions and permissions.

Success: create a project with a bounded budget, execute a dependency-aware plan using Analyst, Builder and Reviewer roles, demonstrate adaptive routing/replanning using actual observed usage, and show artifacts, costs, approval decisions and audit trace across all eight module views. A labeled mock run proves deterministic controls; a separately labeled live run proves provider integration, only with explicit owner approval and keys/cap. No fabricated benchmark or usage data.

### Fixed module scope

| ID | Module | MVP outcome |
|---|---|---|
| M01 | Project Management | Projects, tasks, DAG, acceptance criteria, budget reference, run/task progress |
| M02 | Agent Orchestration | Supervisor, Analyst/Builder/Reviewer, dispatch, review, bounded replan and stop |
| M03 | Prompt Management | Immutable versions, active version, scoped context compiler, budgeted playground |
| M04 | Token Intelligence | Estimated/reserved/actual usage, normalized counts and per-request attribution |
| M05 | AI FinOps | Monetary/token caps, atomic reserve/settle, alerts, approvals, reconciliation |
| M06 | Model Management | Model catalog, pricing snapshots, allowlist, routing, bounded fallback |
| M07 | Evaluation | Deterministic checks, Reviewer verdict, benchmark of four policies |
| M08 | Governance | Local auth, roles/project scope, audit, approvals, stop, server-side keys |

UI navigation retains Overview + Projects, Agents, Prompts, Usage, FinOps, Models, Evaluation, Governance (9 destinations; Overview is not a ninth module). Build each view when its module is implemented, then integrate; do not create a fake dashboard.

Out of scope: fine-tuning, vector DB, SSO, Redis, Kafka, Celery, Kubernetes, microservices, autonomous shell/git access, subscription CLI integration, auto-deployment, enterprise production certification. No copying of old ChargePilot runtime state or credentials. No new Rust subsystem unless a measured bottleneck justifies it after MVP.

## 2. Technology and architecture decisions

| Layer | Selected / candidate | Purpose |
|---|---|---|
| Backend | Python 3.12, uv, FastAPI, Uvicorn, asyncio | API + async execution |
| Contracts | Pydantic v2, pydantic-settings | Typed validated boundaries |
| Data | SQLite, SQLAlchemy 2 async, aiosqlite, Alembic | Local authoritative state |
| Agent workflow | LangGraph (spike before adoption) | Supervisor decision loop only |
| Provider | LiteLLM (spike before adoption), HTTPX as needed | Provider abstraction |
| Token estimator | tiktoken for supported models; provider count API when suitable | Estimates, not billing truth |
| Quality | pytest, pytest-asyncio, Ruff, Pyright | Automated verification |
| Observability | structlog | Structured trace with IDs, redacted secrets |
| UI | Next.js, TypeScript, Tailwind, pnpm; shadcn/ui, Recharts when needed | Management workspace |
| CI / packaging | GitHub Actions, Docker optional near release | Reproducibility |

**Change from previous Word master plan:** use SQLite for this local, single-process MVP instead of PostgreSQL, as in the latest Python stack decision. Do not claim distributed accounting safety. Enable foreign keys on each connection, configure busy timeout, use WAL where supported and explicit atomic write transactions (e.g. `BEGIN IMMEDIATE` or verified conditional updates); use integers for minor/micro monetary units and token counts, not float. Test concurrent admissions using separate connections to a file DB. If scale/locking tests fail, stop and discuss PostgreSQL rather than weakening constraints. LangGraph is a candidate, not a second authoritative scheduler. Do not adopt both an AO scheduler and LangGraph as competing state machines.

```mermaid
flowchart TD
 UI[Management UI] --> API[FastAPI / authorization]
 API --> S[Supervisor decision loop]
 S --> V[Action / plan validator]
 V --> D[Authoritative DAG scheduler]
 D --> W[Analyst / Builder / Reviewer]
 W --> P[Prompt / context compiler]
 S --> G[Budgeted gateway]
 P --> G
 G --> B[Reserve / admission / policy]
 B --> L[Provider adapter / LiteLLM]
 L --> R[Settle / reconcile]
 R --> DB[(SQLite authoritative state)]
 D <--> DB
 B <--> DB
 DB --> API
 R --> S
```

All LLM calls (including Supervisor planning/replanning, workers, retries, evaluator, playground, and any LLM-based compression) use the same budgeted gateway. No direct provider bypass. LLM-generated output is untrusted data, never an authorization grant. Supervisor cannot increase its own caps, change allowlists, authorize itself or execute arbitrary code. Builder emits text artifacts only. No external calls inside DB write transactions. Durable state is authoritative; LangGraph state/checkpoints, if adopted, must not independently own budget or task transitions.

## 3. Owner-controlled development protocol

| Stage | Owner | Claude |
|---|---|---|
| Phase 0 | Review setup, run locally, approve baseline | Scaffold only using setup prompt, then stop |
| Before a module | Select one ID, inspect dependencies, define acceptance | Explain designs, draft contracts or review plan when asked |
| Implementation | Write business logic and tests, make design choices | Read-only guidance by default; edits only if explicitly requested for named files/task |
| Verification | Run tests, inspect diff, review edge cases, approve | Review code or help diagnose within approved scope; no auto-fixes outside scope |
| Handoff | Accept/reject, commit if desired, choose next task | Record evidence if requested; stop, never proceed autonomously |

One module at a time. When a dependency is missing, stop, document it and obtain owner approval for the prerequisite; do not silently implement a second module. For tightly coupled M04/M05/M06, define shared contracts before coding; one module may use clearly labeled test doubles of another until integrated. `CONTRACT_DEFINED` is not `DONE`.

Status values: `NOT_STARTED`, `DESIGN_REVIEW`, `CONTRACT_DEFINED`, `IN_PROGRESS`, `TESTED_LOCAL`, `OWNER_ACCEPTED`, `BLOCKED`, `DEFERRED`. A module's local tests do not imply end-to-end integration. No milestone is completed without actual evidence.

Before implementation for each module: document use cases, state invariants, data schema and migration, API request/response/error contracts, dependency boundaries, test matrix, and one UI acceptance scenario. After: run relevant unit/integration tests, full suite, lint/typing, frontend checks where changed; record results, changed files, known gaps and evidence. Owner reviews diff before commit. No automatic push/deploy.

## 4. Day 1 foundation and technical spike (owner-led)

Phase 0 setup is covered by `TOKENFLOW_SETUP_PROMPT.md`. After owner acceptance, perform a small disposable spike: check installed dependency compatibility, LangGraph structured output and bounded loop, LiteLLM mock + usage metadata normalization, timeout/errors, unknown usage, pricing snapshot, SQLite atomic reserve with contention. No live call without authorization. Capture commands, versions and observed results in `docs/decisions/` or `docs/evaluation/`. Keep spikes out of production code unless reviewed.

### Shared contracts to review before implementation

These are design proposals, not permission to implement multiple modules. Keep the smallest required interface and freeze semantics before crossing module boundaries.

- `Project`, `Task`, `Run`, `AgentRun`, `TaskDependency`, `Artifact`: scoped identifiers, immutable links, statuses and timestamps. DAG must be acyclic; dispatch only ready tasks.
- `LLMRequest`: project/run/task (task optional for Supervisor)/agent/model/prompt version IDs, unique request and attempt IDs, context, max output tokens, policy reference.
- `UsageRecord`: estimated/reserved/actual values as separate fields, normalized non-overlapping input/output totals, optional cached/reasoning breakdown (subsets when provider defines them so), raw metadata/source, explicit unknowns; never fill missing actuals with zero or estimate as actual.
- `PricingSnapshot`: version/currency/effective timestamp, rates and billing categories for model; preserve snapshot per request. Unknown price blocks paid admission until configured.
- `Reservation` / `BudgetDecision`: integer caps, spent, outstanding reserve, approved changes, denial reason, idempotency and settlement status. Charge upper bounds depend on provider capabilities; unknown charge or unbounded cost fails closed.
- `AgentAction`: validated enum of PLAN, DISPATCH, REPLAN, REQUEST_APPROVAL, STOP, FINISH (adjust with owner). Schema contains scoped IDs, rationale and proposed changes; no arbitrary tool invocation. Reject illegal transitions and exhausted step/retry caps.
- `EvaluationResult`, `AuditEvent`, `Approval`: verdict/evidence, actor, scope, target/version, decision, timestamps, append-only semantics.

Cross-cutting error codes proposed: `INVALID_PLAN`, `DEPENDENCY_NOT_READY`, `BUDGET_EXHAUSTED`, `UNKNOWN_PRICE`, `MODEL_NOT_ALLOWED`, `USAGE_UNKNOWN`, `PROVIDER_TIMEOUT`, `RUN_STOPPED`, `FORBIDDEN`. Validate owner-approved naming in contract docs; no silent swallowing of failures.

## 5. Implementation order and module cards

IDs remain unchanged. Order is dependency-first, not numerical. Temporary test doubles are allowed in tests only. The initial contract work is deliberately separate from functional implementation.

### M01 — Project Management

**Build yourself:** project/task/run lifecycle, DAG validation, acceptance criteria, progress from actual state, project budget reference (M05 owns accounting). Basic API and Project/task view. No LLM calls.

**Use:** FastAPI/Pydantic/SQLAlchemy; stdlib graph algorithms (`graphlib` optional), pytest. **Do not outsource:** task state machine or dependency rules.

**Acceptance:** create/update project and tasks; reject cycles, cross-project links and illegal transitions; dependencies block execution; persistence survives restart; progress reflects persisted state. Tests: duplicate IDs, cycle, diamond DAG, empty plan, failure/stop. Governance rules are enforced on integration with M08; before that keep local-only and no real user data.

### M06 — Model Management (catalog first; routing tested with M04/M05 contracts)

**Build yourself:** catalog of at least two model tiers, immutable pricing snapshots, allowlist, deterministic candidate filtering/scoring, fallback policy bounded by max attempts, reason codes. Distinguish model choice from paid request admission.

**Use:** provider documentation and LiteLLM metadata after spike; explicit owner-configured model/pricing fixtures. No live price assumptions. **Acceptance:** unknown model/price denied; disallowed model never chosen; routing filters budget/context/capability constraints; fallback re-admits per attempt; historical pricing stable after catalog update. UI: model catalog + routing explanation. Use test doubles for usage and budget contracts until their modules are ready.

### M04 — Token Intelligence

**Build yourself:** provider usage normalization, request/attempt-level attribution, token estimator abstraction, estimated/reserved/actual distinction, immutable/idempotent usage events, aggregate query and usage view. Cached/reasoning tokens are optional breakdowns, not automatically added again to totals.

**Use:** tiktoken only on compatible model, provider counting where suitable, LiteLLM response metadata via adapter. **Acceptance:** exact supported fixture counts; unknown fields stay null; estimates labeled; duplicate response not double counted; failed/retried calls tracked separately; aggregations reconcile to request records; token usage unknown visible. Tests: OpenAI/Anthropic-style fixtures, incomplete metadata, zero actual, duplicate IDs, cached subset.

### M05 — AI FinOps and budgeted gateway

**Build yourself:** budget accounts, reservations, monetary/token admission, settle/release/reconcile, cap changes only through owner-approved action, usage ledger transaction integration, atomic request idempotency, budgeted provider gateway. Separate deterministic admission from actual remote invocation. Track retry/evaluation/planning costs. UI: spent/reserved/available, warnings, unknowns and approval status.

**Use:** SQLite transactions + constraints, SQLAlchemy, LiteLLM adapter and fake providers. **Acceptance:** atomic cap check including outstanding reservations; concurrent calls never over-admit; reserve before every provider attempt; settlement at most once; known no-charge release only; uncertain timeout retains outstanding reserve or explicit unresolved liability; duplicate/out-of-order events safe; actual overrun recorded honestly, block new admissions and require reconciliation. If provider cannot guarantee a hard external charge bound, document it and deny unbounded calls. Tests: concurrent last-budget race, retries, restart, unknown price/usage, rounding, actual > reserve, dual token/money cap. Never label an internal admission cap a guaranteed provider billing cap.

### M03 — Prompt Management

**Build yourself:** prompt registry and immutable version history, active version pointer, scoped context selection/assembly, tokenizer estimate before execution, context-window budget (system + messages + tools + output headroom), deterministic trimming of optional context, preservation of required instructions and acceptance criteria. Playground uses same gateway. UI: editor, versions, preview, playground.

**Use:** Pydantic, compatible tokenizer, LangGraph state if adopted; AO L0–L5 as design reference only. **Acceptance:** editing creates new version; runs preserve original version; compiler rejects oversized mandatory context or asks for approval/replan; no leaking other projects; trimming does not remove required constraints; playground cannot bypass budget. Tests: huge context, immutable old version, malformed templates, unsupported tokenizer, scope.

### M02 — Agent Orchestration

**Build yourself:** one authoritative persisted DAG scheduler, bounded Supervisor loop, structured action validation, Analyst/Builder/Reviewer contracts, scoped artifacts, stop/retry/replan, failure recovery. Supervisor observes real normalized usage and available budget; can propose permitted cheaper model, reduce optional context, split/reschedule tasks, request approval or stop. All paid actions revalidate policy and go through gateway.

**Use:** LangGraph if spike proves appropriate for decision loop; asyncio for local execution with bounded concurrency; portable AO patterns only after review. **Acceptance:** real structured plan creates validated DAG; execute dependencies in order with independent tasks optionally concurrent; worker output cannot self-authorize; Reviewer verdict causes bounded revision; budget pressure changes a permissible action or stops; invalid JSON rejected; cancellation prevents further admission after stop is committed (already admitted/in-flight calls may still incur usage and must reconcile); recover persisted run safely without replaying unknown paid attempts. Tests: mock deterministic traces, cycle/invalid action, worker fail, deadline, infinite replan prevention, exhausted budget, prompt injection, cancellation/restart. UI: timeline, role, decision rationale, task status, artifacts. Live evidence separate from mock.

### M08 — Governance

**Build yourself:** project membership and permissions, server-side authorization per endpoint/service, project scoping, approval binding to exact target/action/version with expiry and idempotency, scoped service identities, stop semantics and append-only application audit. Use Admin, Project Manager, Developer, Viewer roles; Supervisor/worker cannot grant permissions. UI: approvals/audit. Integrate guards across M01–M06 before exposing any real data or live keys to UI.

**Use:** vetted password hashing/session or local seeded user mechanism with actual authentication; no homegrown cryptography. **Acceptance:** unauthenticated/unauthorized rejected; cross-project access denied on reads AND writes; expired/replayed/changed approval rejected; no secret in logs or response; stop blocks new admissions; audit records actor and decision. No claim of tamper-proof logs, SSO or production-grade security. Tests: IDOR, privilege escalation, invalid session, approval replay, secret redaction, stop race. M07 must use same policy and permissions.

### M07 — Evaluation

**Build yourself:** deterministic acceptance checks + budgeted Reviewer evaluation, frozen workload fixtures, experiment runner, policy comparators and truthful report, benchmark UI. Compare four proposed policies on identical workloads/caps/model availability: P0 fixed-model baseline; P1 deterministic cost-aware routing; P2 routing + context budgeting; P3 adaptive Supervisor routing/replan. All policies obey same safety gates; don't make baseline intentionally unsafe. Freeze quality criteria and seeds; label mock/live and controlled/observational results. Record successes, quality, token usage, costs, retries, latency, budget denials and unknown outcomes. Keep paid evaluator cost in accounting.

**Use:** pytest/fixtures, standard timing, Recharts. **Acceptance:** deterministic evaluator reproducible; report counts and denominators correct; unsupported/unknown cost remains unknown; compare matched workloads; no claim of savings if quality/success degrades without reporting that tradeoff; failed/blocked work counted. Mock benchmark measures policy behavior, not live model quality or true provider latency. UI: evaluations and benchmark report.

## 6. Data and API roadmap (contracts only until respective module)

Proposed tables grouped by ownership: M01 projects/tasks/task_dependencies/project_runs; M06 models/model_prices; M04 llm_requests/usage_events; M05 budget_accounts/reservations; M03 prompts/prompt_versions; M02 agent_runs/artifacts; M08 users/memberships/approvals/audit_events (organizations optional for a personal single-org MVP; enforce project scope regardless); M07 evaluations/benchmark_runs. Actual schema is reviewed per module. Every business record has an explicit ownership path; all calls carry project/run/request/attempt attribution. Unique keys, FK constraints, nonnegative counts/costs. No speculative business migrations in Phase 0.

| Module | API direction (review before implementation) |
|---|---|
| M01 | GET/POST /projects; GET/PATCH /projects/{id}; GET/POST /projects/{id}/tasks; GET /runs/{id} |
| M06 | GET /models; PATCH /models/{id}; pricing versions |
| M04 | GET /usage?project_id=...; GET /requests/{id} |
| M05 | GET /projects/{id}/budget; GET /projects/{id}/costs |
| M03 | GET/POST /prompts; POST /prompts/{id}/versions; POST /prompts/{id}/playground |
| M02 | POST /projects/{id}/runs; POST /runs/{id}/stop; GET /runs/{id}/agents; GET /runs/{id}/events |
| M08 | Auth/session; GET /projects/{id}/audit; POST /approvals/{id}/resolve |
| M07 | GET /runs/{id}/evaluations; GET /benchmarks |

Use polling initially if SSE is not needed to satisfy the timeline. Never add unauthenticated business endpoints to a publicly reachable environment. No deployed environment in Phase 0.

## 7. Open-source reuse and ChargePilot boundary

| Reuse candidate | Decision / evidence needed |
|---|---|
| FastAPI, SQLAlchemy, Pydantic | Adopt infrastructure; self-design domain invariants |
| LiteLLM, LangGraph | Validate API compatibility, typed outputs, timeout/retries, usage, side effects and overhead; pin only after spike |
| tiktoken | Use for compatible models; document unsupported/estimated counts |
| AO DAG/scheduler, task contracts | Reference patterns; extract only if authorized, isolated, dependency-compatible and tested |
| AO L0–L5 context, handoffs/checkpoints/QA | Reference and adapt to TokenFlow context/budget constraints; verify isolated fixtures |
| AO accounting, runtime DB, config, launchers | NO-GO for direct reuse; clean implementation; never copy secrets or private artifacts |

Do not fork the entire AO system. No presumption that old code is correct or reusable. Record source path/revision, license/authorization, extraction diff, dependencies and test evidence in an ADR before any adoption. If evidence is poor, implement a small clean version. No AO source inspection or test rerun is claimed by this document.

## 8. Seven-day execution schedule (51 hours, target)

| Day | Hours | Owner scope in sequence | Exit checkpoint |
|---|---:|---|---|
| D1 | 7 | Phase 0 via Claude; owner review/spike/contracts; begin M01 if accepted | Local foundation green; contracts reviewed; M01 progress documented |
| D2 | 8 | Finish M01, then M06 catalog, then M04 core | DAG valid; catalog/price snapshots; normalized usage fixtures |
| D3 | 8 | M05 core gateway, reservation/settlement tests | Atomic admission; accounting reconciles mock calls |
| D4 | 7 | M03 context/prompt, then M02 design/start | Versioned compiler; validated Supervisor contracts |
| D5 | 8 | Finish M02 then integrate its UI with previous module views | Bounded mock end-to-end run; decisions/artifacts visible |
| D6 | 7 | M08 governance, then M07 evaluation | Scoped auth/approval/stop; benchmark fixtures and quality gates |
| D7 | 6 | Finish M07 if needed, integration UI, regression, demo/docs | Actual 8-module status, reproducible demo, evidence-backed report |

This reorders the original seven-day roadmap to support owner-led serial work; not a parallel Claude implementation plan. Every day can spill over. Do not start a dependent module with a failed gate. Allocate approximately 30–45 minutes daily within the budget for integration/tests. If time runs short, first defer visual polish, SSE, advanced compression, sophisticated routing heuristics, Docker packaging, extra live runs. Keep all eight module names and minimal functional scope; explicitly mark incomplete modules `DEFERRED`/`BLOCKED`, never simulate completeness. Never cut admission, settlement, authorization or stop safety to meet schedule. M08 controls must be accepted before any external exposure or real project data; mock-only local runs allowed earlier. If no paid cap/keys are provided, live demonstration remains NOT_RUN.

## 9. Evidence and release criteria

- Local reproducible install from lockfiles; actual commands, versions and pass/fail output saved. No invented results. Full backend tests, frontend checks, migration from clean DB, restart persistence, concurrency and security regression.
- Demo: create “API quality audit” project with illustrative configurable $2 cap (not a live spend authorization); Supervisor plans Analyst → Builder → Reviewer; Builder produces patch text/test plan against harmless fixture; budget-pressure fixture demonstrates route/context adaptation or denial. No actual repo editing. Observe usage/cost/approvals/audit/artifacts across all module views.
- For benchmark report retain dataset, policy versions, seeds, model/prices, environment, sample counts, raw outcomes and failure cases. Report cost per accepted task only with defined denominator and unknown-cost treatment; compare quality and success alongside cost.
- README: architecture, setup, demo, limits, actual screenshots, tests and provenance. CV claims only supported by observed evidence. No production-ready claim for local SQLite MVP; no live provider success claim based solely on mock tests.

## 10. Owner module worksheet (copy per module)

```text
Module ID / name:
Owner goal / acceptance criteria:
Dependencies accepted / mocks remaining:
ADR and contracts reviewed:
Files permitted to change:
Tasks I will implement myself:
Specific Claude assistance (optional):
Tests to write / commands actually run:
Results and evidence links:
Known limitations / security & accounting risks:
Status:
Owner approval / commit reference:
Next module (not started automatically):
```

### Reusable Claude prompt for each future session

> Read CLAUDE.md, TOKENFLOW_PLAN.md and docs/progress/STATUS.md. I am working on [MODULE_ID] only. First explain its responsibilities, data flow, dependencies, invariants and proposed implementation steps. Review my existing code and suggest tests. Do not write or modify code unless I explicitly authorize a specific task/file. Do not implement another module, alter contracts, call live providers, commit or deploy. Stop after the requested explanation/review and list the evidence or blockers. I will decide what to implement next.

## 11. Starting status (before Claude setup)

| Item | Status | Evidence |
|---|---|---|
| Phase 0 | NOT_STARTED | No repository/toolchain inspected in this conversation |
| Technical spike/contracts | NOT_STARTED | Candidate stack, not compatibility-tested |
| M01 | NOT_STARTED | — |
| M02 | NOT_STARTED | — |
| M03 | NOT_STARTED | — |
| M04 | NOT_STARTED | — |
| M05 | NOT_STARTED | — |
| M06 | NOT_STARTED | — |
| M07 | NOT_STARTED | — |
| M08 | NOT_STARTED | — |

First action: place both Markdown files at repo root, open Claude Code there, send the Phase 0 prompt, and review its handoff. Owner then selects the next scoped task. Do not give the master plan alone as a build-all instruction.
