# Database Design

**Status:** Logical design proposal. Physical schema and migrations are deferred to implementation.

## 1. Principles

- PostgreSQL stores metadata and references, not large dataset/model binaries.
- Use UUID primary keys and UTC timestamps.
- Keep workflow events append-only.
- Store provider secrets outside the database or in a managed secret store; never store plaintext API keys.
- Use JSONB only for versioned configuration or provider-specific metadata, not as a substitute for relational constraints.

## 2. Core entities

| Entity | Key fields | Purpose |
|---|---|---|
| users | id, email/identity subject, created_at | Owner identity; single-owner first release |
| projects | id, owner_id, name, description, status, created_at | ML project workspace |
| datasets | id, slug, name, source_uri, version, license, metadata_json | Registered dataset definitions |
| dataset_revisions | id, dataset_id, source_revision, checksum, retrieved_at, metadata_json | Dataset provenance |
| workflows | id, project_id, status, objective, idempotency_key, created_at | Orchestrated user request |
| workflow_steps | id, workflow_id, step_key, agent_role, status, input_json, output_json | Ordered workflow tasks |
| workflow_events | id, workflow_id, step_id, event_type, payload_json, occurred_at | Append-only audit/state history |
| experiments | id, project_id, workflow_id, dataset_revision_id, status, seed, config_json, code_revision | Reproducible ML run |
| metrics | id, experiment_id, metric_name, metric_value, split, class_label | Evaluation results |
| artifacts | id, experiment_id, artifact_type, storage_uri, checksum, size_bytes, metadata_json | Model/report/plot references |
| agent_invocations | id, workflow_id, step_id, provider, model, status, usage_json, latency_ms | Agent invocation metadata |
| approvals | id, workflow_id, action_type, status, requested_at, decided_at, decided_by | Human approval gates |
| usage_records | id, workflow_id, provider, service, units, estimated_cost, currency, created_at | Budget accounting |

## 3. Relationships

- One user owns many projects.
- One project has many workflows and experiments.
- One dataset has many dataset revisions.
- One workflow has many steps, events, approvals, and agent invocations.
- One experiment references exactly one dataset revision and has many metrics and artifacts.
- A workflow may create one or more experiments.

## 4. Data lifecycle

- Dataset files are downloaded to ephemeral worker storage and may be cached temporarily.
- Dataset provenance and checksum are stored in the database.
- Model weights, plots, and reports are stored in object storage.
- Database rows store artifact URIs and checksums.
- Retention and deletion policies must remove unneeded artifacts without breaking audit records.

## 5. Integrity requirements

- Enforce foreign keys and unique constraints for idempotency keys within the appropriate scope.
- Validate workflow state transitions in application logic and record each transition.
- Prevent duplicate metric rows for the same experiment/metric/split/class key.
- Store metric values as numeric types with explicit metric names and split identifiers.
- Keep test-set metrics distinct from validation metrics.
- Do not persist raw secrets in JSON fields or logs.

## 6. Open decisions

Exact identity model, retention periods, database provider, artifact bucket, and schema partitioning are deferred until deployment and cost validation. Initial implementation should use migrations from the first schema change.
