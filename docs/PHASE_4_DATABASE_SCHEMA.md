# Phase 4 — Relational Database Schema

**Status:** Draft for owner review  
**Database:** PostgreSQL (Supabase Free planned for demo; not provisioned by this document)  
**Conventions:** UUID primary keys, UTC `timestamptz`, snake_case, explicit foreign keys.

## 1. Entity relationship overview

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

## 2. Tables and constraints

### users
- `id uuid PK`
- `identity_subject text UNIQUE NOT NULL` — external auth subject; never store provider password.
- `email text NULL`, `created_at timestamptz NOT NULL`, `updated_at timestamptz NOT NULL`.

### projects
- `id uuid PK`, `owner_id uuid FK users(id) NOT NULL`
- `name varchar(120) NOT NULL`, `description varchar(2000) NULL`
- `status text NOT NULL CHECK (status IN ('active','archived'))`
- `created_at`, `updated_at`, `archived_at timestamptz NULL`.
- Index: `(owner_id, updated_at DESC)`. Archive instead of physical delete in initial release.

### datasets
- `id uuid PK`, `slug varchar(80) UNIQUE NOT NULL`, `name varchar(160) NOT NULL`
- `description text NULL`, `enabled boolean NOT NULL DEFAULT true`, `created_at timestamptz NOT NULL`.
- Dataset slug `fashion-mnist` is seeded from the reviewed Phase 2 registry; registry provenance remains canonical.

### dataset_revisions
- `id uuid PK`, `dataset_id uuid FK datasets(id) NOT NULL`
- `source_revision text NOT NULL`, `registry_version text NOT NULL`
- `source_uri text NOT NULL`, `license_notice text NOT NULL`
- `checksums jsonb NOT NULL`, `validation_report jsonb NOT NULL`
- `created_at timestamptz NOT NULL`.
- Unique: `(dataset_id, source_revision, registry_version)`.

### workflows
- `id uuid PK`, `project_id uuid FK projects(id) NOT NULL`
- `objective varchar(2000) NOT NULL`, `status text NOT NULL`
- `idempotency_key varchar(128) NOT NULL`, `request_hash char(64) NOT NULL`
- `contract_version varchar(16) NOT NULL`, `created_at`, `updated_at`, `finished_at timestamptz NULL`.
- Check status: `queued, planning, awaiting_approval, running, succeeded, failed, cancelled`.
- Unique: `(project_id, idempotency_key)`; index `(project_id, created_at DESC)`.

### workflow_steps
- `id uuid PK`, `workflow_id uuid FK workflows(id) NOT NULL`
- `step_key varchar(100) NOT NULL`, `ordinal integer NOT NULL CHECK (ordinal >= 0)`
- `agent_role varchar(60) NOT NULL`, `status text NOT NULL`
- `input_json jsonb NOT NULL`, `output_json jsonb NULL`
- `started_at`, `finished_at timestamptz NULL`, `created_at timestamptz NOT NULL`.
- Unique: `(workflow_id, step_key)`, `(workflow_id, ordinal)`.

### workflow_events
- `id uuid PK`, `workflow_id uuid FK workflows(id) NOT NULL`
- `step_id uuid FK workflow_steps(id) NULL`, `sequence bigint NOT NULL CHECK (sequence > 0)`
- `event_type varchar(100) NOT NULL`, `actor_type varchar(30) NOT NULL`, `actor_id uuid NULL`
- `payload_json jsonb NOT NULL`, `schema_version varchar(16) NOT NULL`, `occurred_at timestamptz NOT NULL`.
- Unique: `(workflow_id, sequence)`; index `(workflow_id, occurred_at)`.
- Application DB role should have INSERT/SELECT but no UPDATE/DELETE on this table in deployed environments.

### approvals
- `id uuid PK`, `workflow_id uuid FK workflows(id) NOT NULL`
- `action_type varchar(80) NOT NULL`, `action_payload jsonb NOT NULL`
- `action_hash char(64) NOT NULL`, `status text NOT NULL CHECK (status IN ('pending','approved','rejected','expired','cancelled'))`
- `requested_by_type varchar(30) NOT NULL`, `requested_by_id uuid NULL`
- `decided_by uuid FK users(id) NULL`, `reason varchar(1000) NULL`
- `expires_at timestamptz NOT NULL`, `requested_at timestamptz NOT NULL`, `decided_at timestamptz NULL`.
- Index: `(status, expires_at)`. Only owner identity may decide; service/agent identities cannot.

### experiments
- `id uuid PK`, `project_id uuid FK projects(id) NOT NULL`, `workflow_id uuid FK workflows(id) NOT NULL`
- `dataset_revision_id uuid FK dataset_revisions(id) NOT NULL`
- `model_family varchar(60) NOT NULL`, `status text NOT NULL`
- `seed bigint NOT NULL`, `config_json jsonb NOT NULL`, `run_spec_hash char(64) NOT NULL`
- `code_revision varchar(64) NOT NULL`, `created_at`, `updated_at timestamptz NOT NULL`.
- Index: `(project_id, created_at DESC)`; `(workflow_id)`.

### experiment_attempts
- `id uuid PK`, `experiment_id uuid FK experiments(id) NOT NULL`
- `attempt_number integer NOT NULL CHECK (attempt_number > 0)`
- `status text NOT NULL CHECK (status IN ('queued','running','succeeded','failed','cancel_requested','cancelled','interrupted'))`
- `worker_ref varchar(160) NULL`, `started_at`, `heartbeat_at`, `finished_at timestamptz NULL`
- `failure_code varchar(100) NULL`, `failure_summary varchar(1000) NULL`, `created_at timestamptz NOT NULL`.
- Unique: `(experiment_id, attempt_number)`.

### metrics
- `id uuid PK`, `experiment_id uuid FK experiments(id) NOT NULL`
- `evaluation_revision integer NOT NULL CHECK (evaluation_revision > 0)`
- `split varchar(20) NOT NULL CHECK (split IN ('validation','test'))`
- `metric_name varchar(80) NOT NULL`, `class_label varchar(80) NULL`
- `metric_value numeric(18,10) NOT NULL`, `created_at timestamptz NOT NULL`.
- Unique: `(experiment_id, evaluation_revision, split, metric_name, class_label)`.
- Keep test metrics distinct from validation metrics; metric values are immutable after finalization.

### artifacts
- `id uuid PK`, `experiment_id uuid FK experiments(id) NOT NULL`
- `kind varchar(60) NOT NULL`, `format varchar(40) NOT NULL`
- `storage_key text NOT NULL UNIQUE`, `sha256 char(64) NOT NULL`
- `size_bytes bigint NOT NULL CHECK (size_bytes >= 0)`, `content_type varchar(120) NOT NULL`
- `metadata_json jsonb NOT NULL`, `created_at timestamptz NOT NULL`.
- Store object key, not public URL or credentials. Access is mediated by backend.

### agent_invocations
- `id uuid PK`, `workflow_id uuid FK workflows(id) NOT NULL`
- `step_id uuid FK workflow_steps(id) NULL`, `role varchar(60) NOT NULL`
- `provider varchar(80) NULL`, `model varchar(120) NULL`
- `contract_version varchar(16) NOT NULL`, `status varchar(30) NOT NULL`
- `usage_json jsonb NULL`, `latency_ms integer NULL`, `error_code varchar(100) NULL`
- `created_at timestamptz NOT NULL`.
- Persist only redacted metadata; no API keys or raw provider credentials.

### usage_records
- `id uuid PK`, `workflow_id uuid FK workflows(id) NULL`
- `service varchar(80) NOT NULL`, `provider varchar(80) NOT NULL`
- `quantity numeric(18,6) NOT NULL`, `unit varchar(40) NOT NULL`
- `estimated_cost numeric(12,4) NOT NULL DEFAULT 0`, `currency char(3) NOT NULL DEFAULT 'INR'`
- `created_at timestamptz NOT NULL`.
- Index: `(created_at, provider)`; budget checks must happen before a paid operation.

## 3. Indexing and query patterns

- Owner project list: `projects(owner_id, updated_at DESC)`.
- Workflow history: `workflows(project_id, created_at DESC)`.
- Workflow event stream: unique `(workflow_id, sequence)`.
- Experiment list: `experiments(project_id, created_at DESC)`.
- Pending approvals: partial index on `approvals(expires_at)` where status = 'pending'.
- Artifact lookup: `artifacts(experiment_id, kind)`.
- Avoid JSONB GIN indexes until real query patterns justify them.

## 4. Migration and rollback policy

- Alembic is the only schema change path; never edit deployed schema manually.
- One logical schema change per migration; migration files are committed with code.
- Migrations must be forward-only in normal deployment. A rollback plan is either a tested downgrade or a documented compensating migration.
- Before destructive or data-transforming migration: export database, test against representative data, and verify restore procedure.
- CI must create an empty database, apply all migrations, run schema tests, and verify downgrade where supported.
- Do not run migrations automatically from every API replica at startup; use a single controlled release step.
- No live database is provisioned or modified in Phase 4.

## 5. Retention and deletion

- Archive projects; preserve workflow/event/experiment provenance by default.
- Artifact retention defaults remain an owner decision before Phase 8; never delete artifacts required by a published reproducibility report.
- Account deletion and multi-user retention policy are outside initial single-owner scope and require explicit design before public multi-user use.
