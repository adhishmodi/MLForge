# Phase 4 — Worker and ML Run Contracts

**Status:** Draft for owner review  
**Contract version:** `1.0`  
**Execution:** Cloud-only, CPU required, GPU optional; worker filesystem is disposable.

## 1. Run specification

A worker accepts one validated, immutable run specification. It does not accept arbitrary source code or shell commands.

```json
{
  "schema_version": "1.0",
  "run_id": "UUID",
  "attempt_id": "UUID",
  "project_id": "UUID",
  "workflow_id": "UUID",
  "dataset": {
    "dataset_id": "fashion-mnist",
    "registry_version": "1.0",
    "source_revision": "pinned-upstream-revision",
    "expected_checksum_set": "registry-reference"
  },
  "task": "image_classification",
  "split": {
    "strategy": "seeded_train_validation",
    "validation_fraction": 0.1,
    "seed": 42,
    "official_test_locked": true
  },
  "preprocessing": {
    "version": "1.0",
    "image_size": [28, 28],
    "channels": 1,
    "normalization": "to_tensor_0_1"
  },
  "model": {
    "family": "baseline",
    "config": {}
  },
  "compute": {
    "preference": "cpu",
    "gpu_optional": true,
    "max_runtime_seconds": 14400
  },
  "provenance": {
    "code_revision": "git-commit-sha",
    "environment_lock_hash": "sha256:..."
  }
}
```

The schema must reject unknown model families, unsupported split strategies, invalid seeds, excessive runtime, and any attempt to use the official test split for training or validation. The registry supplies the authoritative archive checksums; a caller cannot replace them in a run request.

## 2. Dispatch contract

`submit_run(spec, idempotency_key) -> RunAccepted`

RunAccepted fields:
- `run_id`, `attempt_id`, `status` (`queued` or `already_exists`)
- `spec_hash` (SHA-256 over canonicalized validated specification)
- `accepted_at` (UTC timestamp)

The dispatch adapter must verify project/workflow ownership, workflow state, approval gates, budget mode, schema version, and idempotency before accepting work. The first implementation can dispatch manually/on-demand; it must not imply a durable background queue exists.

## 3. Status contract

Statuses: `queued`, `running`, `cancel_requested`, `succeeded`, `failed`, `cancelled`, `interrupted`.

Status update fields: `run_id`, `attempt_id`, `status`, `sequence`, `occurred_at`, optional `progress`, optional `failure`.

Progress is advisory and bounded: `stage`, `completed`, `total`, `unit`, `message`. It must not include secrets or raw data samples.

## 4. Result contract

A successful result includes:
- matching `run_id`, `attempt_id`, and `spec_hash`;
- dataset revision and validation report reference;
- preprocessing/model configuration and environment manifest;
- seed, code revision, library versions, execution device, duration;
- metrics: accuracy, macro precision, macro recall, macro F1, per-class metrics, confusion matrix;
- artifact manifest entries: logical kind, format, size, SHA-256, object key/reference;
- completed timestamp and result schema version.

A result is accepted only when every artifact checksum is verified, all required metrics are present and finite, the official test set has not been used for model selection, and the result matches the active attempt. Metrics are immutable after acceptance.

## 5. Failure contract

Failure fields: `code`, `category`, `retryable`, `safe_message`, optional `stage`, optional `diagnostic_ref`.

Initial categories:
- `validation` — non-retryable;
- `integrity` — non-retryable;
- `resource_exhausted` — retry only with changed safe resource settings;
- `transient_io` — bounded retry;
- `cancelled` — terminal;
- `internal` — bounded retry only after recording attempt evidence.

Never return credentials, full environment variables, private object URLs, or raw stack traces to the API client.

## 6. Cancellation and checkpointing

- Worker polls or receives cancellation at safe boundaries: after download/validation, between epochs, before evaluation, and before artifact publication.
- Checkpoints are optional for the initial small Fashion-MNIST run; if enabled, persist to private object storage with checksum and run/attempt identity.
- Worker restart creates a new attempt unless a compatible checkpoint is explicitly validated.
- Dataset files are re-downloaded from the pinned source when ephemeral cache is lost.
- A run is not successful until all required result metadata and artifacts are durable.

## 7. Artifact manifest

Each artifact entry contains `artifact_id`, `kind`, `format`, `content_type`, `size_bytes`, `sha256`, `storage_key`, `created_at`, and optional versioned metadata. Upload uses deterministic object keys derived from run ID, attempt ID, and artifact kind; overwrite is prohibited unless the same checksum is verified.

## 8. Acceptance tests

- Valid spec accepted; unknown fields/model family rejected.
- Same idempotency key + same payload returns same accepted run; different payload returns 409.
- Wrong workflow state or missing approval blocks dispatch.
- Test-set leakage configuration is rejected.
- Duplicate/out-of-order status updates are ignored or rejected by sequence.
- Result for stale attempt or mismatched spec hash is rejected.
- Missing metric, non-finite metric, or bad artifact checksum prevents success.
- Cancellation and worker interruption preserve prior attempt history.
