# Phase 4 — Implementation Architecture Design

**Status:** Owner-approved; merged to `main` through PR #6 on 2026-12-01  
**Baseline:** Phase 1 logical architecture + Phase 3 approved zero-cost-first topology  
**Scope:** Design only. No application code, cloud provisioning, secrets, paid resources, or deployment.

## 1. Accepted architecture decisions

1. **Modular monolith:** one FastAPI API process, one PostgreSQL metadata database, one React web client, and a separately invokable Python worker.
2. **Repository layout:** one backend Python distribution rooted at `src/mlforge`; frontend remains isolated in `apps/web`. Do not create a second `packages/python` copy of backend modules or duplicate contract definitions.
3. **Canonical contracts:** Python domain/application types and Pydantic boundary schemas are authoritative. Generate OpenAPI and JSON Schema from these models; examples in docs are contract fixtures.
4. **Authentication:** Supabase Auth issues user JWTs. FastAPI validates signature, issuer, audience, expiry, and subject using the project's configured Supabase JWKS. The first release is single-owner: only the configured `MLFORGE_OWNER_SUBJECT` is authorized. No passwords or Supabase service-role key are stored in the app database or browser.
5. **Database:** PostgreSQL is authoritative for users, projects, datasets/revisions, workflows, approvals, experiments/attempts, events, metrics, artifacts metadata, and usage records. R2 holds private binary artifacts.
6. **Worker dispatch:** manual/on-demand only. The API prepares a versioned run package and short-lived, single-attempt worker credential; the owner launches the worker in Colab. No durable queue, scheduler, or always-on Colab assumption exists.
7. **Runtime AI:** disabled. Provider-neutral interface only; deterministic services own data validation, training, metrics, and persistence.
8. **Execution:** CPU required; GPU optional. Worker filesystems are disposable; source data is re-downloaded and verified, while durable artifacts are written to private object storage.
9. **Retention:** project/workflow/experiment metadata and audit events are retained while the owner account exists; no automatic metadata purge in the first release. Unpinned artifacts default to 90 days. Owner-pinned artifacts are retained until explicitly unpinned/deleted. Operational logs default to 30 days and must be redacted. Phase 8 must implement and test cleanup before enabling it.
10. **Project lifecycle:** archive is reversible soft-delete; archived projects are read-only and hidden from default lists. Physical deletion is not part of the first release.

## 2. Repository layout

```text
/
├── apps/
│   └── web/                 # React + TypeScript + Vite
├── src/
│   └── mlforge/
│       ├── domain/          # Entities, enums, invariants; framework-free
│       ├── application/     # Use cases and ports/interfaces
│       ├── infrastructure/ # SQLAlchemy, R2, Supabase JWT adapters
│       ├── api/             # FastAPI routers and HTTP mapping
│       ├── orchestration/   # Workflow transitions, approvals, idempotency
│       ├── agents/          # Typed roles and provider-neutral interface
│       ├── tools/           # Validated deterministic allowlisted tools
│       └── worker/          # Run-spec validation and ML execution
├── migrations/              # Alembic migrations
├── tests/{unit,contract,integration,fixtures}/
├── docs/
├── .github/workflows/
├── pyproject.toml            # Backend package/dependencies
└── README.md
```

No root JavaScript workspace is needed unless the frontend later requires one. Do not duplicate schemas across packages.

## 3. Dependency direction

```text
HTTP / UI / worker adapters
          ↓
Application use cases and ports
          ↓
Framework-free domain model
```

Infrastructure implements application ports. Domain code must not import FastAPI, SQLAlchemy, Pydantic settings, cloud SDKs, provider SDKs, or UI modules. API routers authenticate, validate, call use cases, and serialize responses; they contain no ML logic. Agents propose and interpret; they do not directly mutate authoritative state. The worker owns deterministic dataset loading, preprocessing, training, evaluation, and artifact production.

## 4. Runtime topology and manual worker lifecycle

**Control plane:** browser → Vercel static frontend → FastAPI preview → application services → Supabase PostgreSQL.

**Execution plane:** owner requests a run package → API validates workflow/approval/budget and creates an attempt → owner launches the pinned worker entrypoint in Colab → worker downloads the immutable run specification and dataset → worker executes on CPU (GPU optional) → artifacts go to private R2 → result manifest is submitted and verified → API finalizes the attempt and workflow.

The worker package is not an always-on API. No training runs inside an HTTP request. A queued attempt remains queued until the owner starts it. Lost Colab sessions become interrupted after the configured heartbeat timeout; retry creates a new attempt. No distributed queue is included in Phase 5–7.

## 5. Environments and configuration

| Environment | Purpose | Rules |
|---|---|---|
| test | Unit/contract/integration | Fake auth/object store/provider; disposable DB |
| development | Codespaces | Non-production Supabase project; secrets injected, not committed |
| preview | PR/branch validation | Isolated credentials/data; no paid features by default |
| demo | Owner-approved portfolio demo | Single-owner allowlist, restricted artifact access, budget guard |

Typed settings validate at startup. Missing required secrets fail closed. `.env.example` contains placeholders only. Never fall back to production credentials.

## 6. Consistency, retries, and failure

- A workflow state change and its append-only event commit in one database transaction.
- Approval binds to action type and canonical payload SHA-256; it is one-time, expires, and is consumed atomically with the action.
- Idempotency is scoped by owner/resource and key; same key/same normalized payload replays the original response, same key/different payload returns 409.
- Each retry creates a new attempt; old attempts, logs, and results are immutable.
- Worker result acceptance requires matching experiment/run ID, active attempt ID, spec hash, finite required metrics, and verified artifact checksums.
- Retry only bounded transient failures. Validation, authorization, checksum, unsupported configuration, and budget failures are not automatically retried.
- Cancellation is cooperative at dataset, epoch, evaluation, and artifact-publication boundaries.
- External calls occur outside long DB transactions. No outbox is required until asynchronous dispatch is introduced.

## 7. Security boundaries

- No agent shell, arbitrary Python, unrestricted HTTP, arbitrary SQL, or raw filesystem tool.
- Worker accepts only a validated immutable run spec; no user/agent-supplied executable code.
- Every resource access is owner-scoped server-side; single-owner subject allowlist is enforced after JWT validation.
- Worker credentials are scoped to one attempt, expire quickly, and cannot call owner/admin endpoints.
- R2 buckets remain private; downloads use short-lived authorized URLs.
- Dataset extraction enforces checksum, path traversal, and decompression-size protections.
- Redact tokens, prompts, environment variables, and private object keys from logs.
- No credentials, dataset archives, checkpoints, or model weights in Git.

## 8. Requirement traceability and implementation gate

The final mapping is in [PHASE_4_TRACEABILITY.md](PHASE_4_TRACEABILITY.md). Phase 5 implementation tasks must reference requirement IDs, contract versions, and test names. This design is not evidence that implementation tests have passed.

## 9. Deferred items

Durable queue/scheduler, multi-user roles, account deletion, runtime LLM provider, vector database, microservices, public inference serving, and GPU-specific paths are deferred. Revisit only with measured need and a reviewed ADR.
