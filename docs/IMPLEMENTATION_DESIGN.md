# Phase 4 — Implementation Architecture Design

**Status:** Draft for owner review  
**Baseline:** Phase 1 logical architecture + Phase 3 approved zero-cost-first topology  
**Scope:** Build-ready design only; no application code, cloud provisioning, secrets, paid resources, or deployment.

## 1. Design decisions

1. Begin with a **modular monolith**: one FastAPI application, one PostgreSQL database, and a separately invokable worker package.
2. Keep the worker transport replaceable. Phase 5 may invoke the worker synchronously in a development/test process; Colab integration is a manually initiated adapter, not a permanent queue.
3. Use PostgreSQL as the source of truth for workflow state, approvals, run metadata, events, and artifact metadata. Object storage holds binary artifacts.
4. Use UUID identifiers, UTC timestamps, versioned JSON contracts, and append-only workflow events.
5. Generate OpenAPI from FastAPI/Pydantic models and test it against the API contract examples.
6. Runtime LLM access remains disabled. Agent contracts and a provider-neutral adapter seam are specified, but no provider SDK or key is required in Phase 5.
7. Keep all required paths CPU-compatible. No GPU-specific interface is required in the first implementation.

## 2. Proposed repository layout

```text
/
├── apps/
│   ├── api/                 # FastAPI composition root, routers, dependencies
│   └── web/                 # React + TypeScript + Vite client
├── packages/
│   ├── contracts/           # Shared JSON Schema/Pydantic contract definitions
│   └── python/              # Reusable Python domain/application modules
├── mlforge/
│   ├── domain/              # Entities, enums, invariants; no framework imports
│   ├── application/         # Use cases and ports/interfaces
│   ├── infrastructure/      # SQLAlchemy, object storage, provider adapters
│   ├── api/                 # HTTP routers and request/response mapping
│   ├── orchestration/       # Workflow coordinator and transition policy
│   ├── agents/              # Agent roles, schemas, provider-neutral interface
│   ├── tools/               # Validated allowlisted deterministic tools
│   └── worker/              # Run-spec validation and ML execution entrypoint
├── migrations/              # Alembic migrations
├── tests/
│   ├── unit/
│   ├── contract/
│   ├── integration/
│   └── fixtures/
├── docs/
├── scripts/                 # Safe maintenance/verification commands
├── .github/workflows/
├── pyproject.toml
├── package.json             # Root workspace only if required; otherwise apps/web
└── README.md
```

The final choice between a Python workspace and a single backend package can be made in Phase 5 when dependency tooling is pinned. Do not create duplicate copies of schemas: the Python models are canonical and JSON Schema/OpenAPI artifacts are generated or contract-tested from them.

## 3. Dependency direction

Allowed dependency direction:

```text
API / UI adapters
      ↓
Application use cases
      ↓
Domain model
```

Infrastructure implements application ports and may depend on domain/application abstractions. Domain code must not import FastAPI, SQLAlchemy, Pydantic settings, cloud SDKs, agent SDKs, or UI modules.

- API routers authenticate, validate, call use cases, and serialize responses; they contain no ML logic.
- Orchestration owns workflow transitions, scheduling decisions, approvals, and idempotency.
- Agents return proposals and interpretations; they never directly mutate authoritative state.
- Tools validate arguments and permission context before invoking deterministic application services.
- Worker code owns dataset loading, preprocessing, training, evaluation, and artifact production.
- Persistence adapters own SQL and transaction boundaries.
- Artifact adapters own object upload/download and checksum verification.
- Frontend communicates only through versioned HTTP contracts; it does not access the database or object store directly.

## 4. Runtime topology and process boundaries

**Control plane:** Web client → FastAPI → application services/orchestrator → PostgreSQL.

**Execution plane:** validated run request → worker adapter → isolated worker process/runtime → private object storage → persisted run result.

The API must not hold a request open during training. Workflow creation returns a resource identifier promptly. The first release may expose manual worker dispatch/run status; a durable queue is deferred until a measured need exists. Colab is not an always-on worker or scheduler.

## 5. Configuration and environments

Configuration is loaded once at process startup and validated. Secrets are injected by the hosting environment and never committed.

| Environment | Purpose | Data/services |
|---|---|---|
| test | Unit/contract/integration tests | SQLite or disposable PostgreSQL fixture; fake object store/provider |
| development | Codespaces development | Non-production Supabase project when provisioned; mock AI provider |
| preview | PR/branch validation | Isolated preview credentials/data; no paid features |
| demo | Owner-approved portfolio demo | Restricted credentials, budget limits, explicit artifact access |

Use a typed settings object with explicit required/optional fields. Fail startup when a required secret is absent; do not silently fall back to production credentials or paid services. Keep `.env.example` placeholders only.

## 6. Transaction and consistency rules

- A workflow state change and its corresponding event are committed in the same database transaction.
- Approval is bound to an immutable action payload hash and expires; changing the action invalidates the approval.
- A worker result is accepted only for the current attempt and matching run-spec hash.
- Artifact metadata is committed only after object upload and checksum verification succeed; orphaned objects are cleaned by a later reconciliation task.
- Metrics are immutable once an evaluation result is finalized. Corrections create a new evaluation revision.
- External calls occur outside long database transactions. Use an outbox or persisted dispatch intent if asynchronous dispatch is introduced.

## 7. Failure, retry, and cancellation

- API request retries are safe only for operations with an idempotency key or naturally idempotent semantics.
- Worker attempts have unique IDs. Retrying creates a new attempt; it never overwrites prior logs/results.
- Retry only transient categories (timeouts, temporary provider/storage failures), with bounded exponential backoff and jitter.
- Do not retry validation, authorization, unsupported configuration, checksum mismatch, or budget-block failures automatically.
- Cancellation is cooperative: mark cancellation requested, let the worker stop at safe checkpoints, then persist cancelled/interrupted status.
- On lost worker heartbeat/session, mark attempt interrupted after a configured timeout; the user may explicitly retry.
- A failed artifact upload prevents a run from being marked succeeded.

## 8. Security boundaries

- No unrestricted agent shell, filesystem, or network tools.
- Worker input is a validated, versioned run specification; never accept arbitrary Python code from an agent.
- Enforce project ownership and action permissions server-side.
- Redact credentials, authorization headers, and sensitive prompt fields from logs.
- Artifact URLs are short-lived and generated only after authorization.
- Dataset archives are checksum-verified and extracted with path traversal and decompression-size protections.
- No credentials, dataset archives, checkpoints, or model weights in Git.

## 9. Requirement traceability approach

Maintain a traceability matrix mapping every P0 SRS requirement to: owning module, endpoint/event/schema, and at least one test. The initial mapping is in [PHASE_4_TRACEABILITY.md](PHASE_4_TRACEABILITY.md). Phase 5 implementation tasks must reference these IDs.

## 10. Decisions still requiring owner confirmation

- Confirm the proposed repository/package layout and dependency direction.
- Confirm the API resource names and database entity model.
- Confirm that the first worker dispatch is manual/on-demand, with durable queueing deferred.
- Confirm retention defaults and whether soft-delete is needed for projects.
- Confirm the authentication mechanism before Phase 5; this document intentionally does not invent an identity provider.
