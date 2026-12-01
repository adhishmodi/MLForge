# Phase 4 — Relational Database Schema

**Status:** Owner-approved; implementation is tracked in Phase 5 PR #9  
**Database:** PostgreSQL; Supabase Free is the approved Phase 3 development/demo direction, not provisioned here.  
**Conventions:** UUID primary keys, UTC `timestamptz`, snake_case, explicit foreign keys.

## 1. Entity relationships

```mermaid
erDiagram
  USERS ||--o{ PROJECTS : owns
  PROJECTS ||--o{ WORKFLOWS : contains
  DATASETS ||--o{ DATASET_REVISIONS : versions
  WORKFLOWS ||--o{ WORKFLOW_STEPS : has
  WORKFLOWS ||--o{ WORKFLOW_EVENTS : records
  WORKFLOWS ||--o{ APPROVALS : requests
  WORKFLOWS ||--o{ AGENT_INVOCATIONS : invokes
  WORKFLOWS ||--o{ EXPERIMENTS : creates
  EXPERIMENTS ||--o{ EXPERIMENT_ATTEMPTS : attempts
  DATASET_REVISIONS ||--o{ EXPERIMENTS : used_by
  EXPERIMENTS ||--o{ METRICS : reports
  EXPERIMENTS ||--o{ ARTIFACTS : produces
  USERS ||--o{ APPROVALS : decides
```

## 2. Tables and canonical constraints

- **users:** `id uuid PK`, `identity_subject text UNIQUE NOT NULL` (Supabase Auth `sub`), optional email, created/updated timestamps. No password or provider token is stored.
- **projects:** `id uuid PK`, `owner_id FK users`, name 1–120, optional description max 2,000, status `active|archived`, created/updated/archived timestamps. Index `(owner_id, updated_at DESC)`. Archive is reversible; no physical delete in initial release.
- **datasets:** `id uuid PK`, unique `slug` (initially `fashion-mnist`), name, description, enabled, created_at. API accepts slug; database references UUID.
- **dataset_revisions:** `id uuid PK`, `dataset_id FK`, source_revision, registry_version, source_uri, license_notice, checksums JSONB, validation_report JSONB, created_at. Unique `(dataset_id, source_revision, registry_version)`. Checksums are copied from the canonical Phase 2 registry, not caller input.
- **workflows:** `id uuid PK`, `project_id FK`, objective, status, idempotency_key, request_hash, contract_version, created/updated/finished timestamps. Status check: `queued|planning|awaiting_approval|running|cancel_requested|succeeded|failed|cancelled`. Unique `(project_id,idempotency_key)`; index `(project_id,created_at DESC)`.
- **workflow_steps:** `id uuid PK`, `workflow_id FK`, step_key, ordinal >= 0, agent_role, status, input_json, optional output_json, started/finished/created timestamps. Step status: `pending|running|succeeded|failed|skipped|cancelled`. Unique `(workflow_id,step_key)` and `(workflow_id,ordinal)`.
- **workflow_events:** `id uuid PK`, `workflow_id FK`, optional `step_id FK`, sequence > 0, event_type, actor_type, optional actor_id, payload_json, schema_version, occurred_at. Unique `(workflow_id,sequence)`; index `(workflow_id,sequence)`. Append-only; application DB role receives INSERT/SELECT, not UPDATE/DELETE.
- **approvals:** `id uuid PK`, `workflow_id FK`, action_type, action_payload, action_hash SHA-256, status `pending|approved|rejected|expired|cancelled|consumed`, requested_by_type/id, optional `decided_by FK users`, reason, expires_at/requested_at/decided_at. Owner alone decides; consumption is atomic with action.
- **experiments:** `id uuid PK` (canonical `experiment_id` and worker `run_id`), project_id FK, workflow_id FK, dataset_revision_id FK, model_family, status `queued|running|succeeded|failed|cancelled`, seed, config_json, run_spec_hash, code_revision, current_attempt_number, created/updated timestamps. Index `(project_id,created_at DESC)`, `(workflow_id)`.
- **experiment_attempts:** `id uuid PK`, experiment_id FK, attempt_number > 0, status `queued|running|cancel_requested|succeeded|failed|cancelled|interrupted`, worker_ref, started/heartbeat/finished/created timestamps, failure_code and safe failure_summary. Unique `(experiment_id,attempt_number)`.
- **metrics:** `id uuid PK`, experiment_id FK, evaluation_revision > 0, split `validation|test`, metric_name, optional class_label, numeric metric_value, created_at. Unique `(experiment_id,evaluation_revision,split,metric_name,class_label)`. Immutable after finalization.
- **artifacts:** `id uuid PK`, experiment_id FK, kind, format, unique storage_key, SHA-256, size_bytes >= 0, content_type, metadata_json, created_at, optional `retain_until` and `pinned_by_owner boolean default false`. Store private object key only.
- **agent_invocations:** `id uuid PK`, workflow_id FK, optional step_id FK, role, nullable provider/model, contract_version, status, redacted usage_json, latency_ms, error_code, created_at. No raw secrets or full prompts.
- **usage_records:** `id uuid PK`, optional workflow_id FK, service/provider, quantity, unit, estimated_cost default 0, currency default INR, created_at. Budget checks occur before paid operation.

## 3. Ownership and foreign-key rules

Ownership is derived through `projects.owner_id`; workflows and experiments must reference a project owned by the authenticated subject. Dataset revisions are global read-only registry records. All child-resource reads join through the owning project. Use restrictive foreign keys for workflow/event/experiment provenance; do not cascade-delete audit records.

## 4. Indexes

- `projects(owner_id,updated_at DESC)`
- `workflows(project_id,created_at DESC)`
- unique `workflow_events(workflow_id,sequence)`
- `experiments(project_id,created_at DESC)` and `experiments(workflow_id)`
- partial `approvals(expires_at)` where status = 'pending'
- `artifacts(experiment_id,kind)`
- `experiment_attempts(experiment_id,attempt_number)` unique
- Avoid JSONB GIN indexes until measured query need exists.

## 5. Retention and deletion

- Project archive is reversible; metadata/events remain while the owner account exists. Physical project/account deletion is deferred and must not be simulated by cascading away audit history.
- Unpinned artifacts default to 90 days from creation; owner-pinned artifacts remain until explicitly unpinned/deleted. Phase 8 implements retention cleanup and reports deletions. Never delete an artifact referenced by an owner-pinned reproducibility report.
- Operational logs default to 30 days, redacted, and are not the audit event store.
- No automatic cleanup runs until retention code and tests are enabled.

## 6. Migrations and rollback

Alembic is the only schema-change path. One logical change per migration. Migrations are forward-only in normal deploy; use tested downgrade or compensating migration. Before destructive/data-transforming migration, export DB, test representative data, and verify restore. CI creates an empty DB, applies migrations, runs schema tests, and verifies downgrade where supported. Do not run migrations independently on every API replica. No live DB is provisioned or modified in Phase 4.
