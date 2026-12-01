# Phase 4 — Worker and ML Run Contracts

**Status:** Final design baseline for owner review  
**Contract version:** `1.0`  
**Execution:** Cloud-only, CPU required, GPU optional; worker filesystem disposable; manual Colab launch only.

## 1. Identity model

An **experiment** is the logical run and its UUID is both `experiment_id` and worker `run_id`. An **attempt** is one execution of that experiment and has a new UUID for every retry. Attempt number is monotonically increasing per experiment. Results are accepted only for the current active attempt.

## 2. Immutable run specification

```json
{
  "schema_version":"1.0",
  "run_id":"EXPERIMENT_UUID",
  "attempt_id":"ATTEMPT_UUID",
  "project_id":"PROJECT_UUID",
  "workflow_id":"WORKFLOW_UUID",
  "dataset":{
    "dataset_slug":"fashion-mnist",
    "dataset_revision_id":"DATASET_REVISION_UUID",
    "registry_version":"1.0",
    "source_revision":"pinned-upstream-revision",
    "checksum_manifest_ref":"server-resolved-registry-reference"
  },
  "task":"image_classification",
  "split":{"strategy":"seeded_train_validation","validation_fraction":0.1,"seed":42,"official_test_locked":true},
  "preprocessing":{"version":"1.0","image_size":[28,28],"channels":1,"normalization":"to_tensor_0_1"},
  "model":{"family":"baseline","config":{}},
  "compute":{"preference":"cpu","gpu_optional":true,"max_runtime_seconds":14400},
  "provenance":{"code_revision":"git-commit-sha","environment_lock_hash":"sha256:..."}
}
```

The API resolves the dataset revision and checksum manifest from the Phase 2 registry. Callers cannot replace checksum values. Reject unknown fields/model families, unsupported splits, invalid seeds, excessive runtime, and any use of the official test set for training or validation. Canonical JSON serialization and SHA-256 produce `spec_hash`.

## 3. Manual dispatch protocol

There is no queue or background scheduler. Owner-triggered dispatch performs these steps:

1. API verifies owner/project access, workflow state, required approval, disabled-by-default paid mode, and idempotency.
2. API creates an experiment attempt and immutable run specification.
3. API returns a short-lived (15-minute), single-attempt worker credential once; only the hash is stored. Credential is restricted to fetch-spec, status/heartbeat, artifact upload authorization, and result submission for that attempt.
4. Owner starts the pinned worker entrypoint in Colab and provides the credential through a runtime secret/input, never source code or logs.
5. Worker fetches the spec and pinned Fashion-MNIST archives, verifies published checksums, executes CPU-first, uploads private artifacts, and submits a result manifest.
6. API verifies attempt/spec identity, metric completeness/finiteness, and every artifact checksum before accepting success. Credential is revoked on terminal result or expiry.

If the Colab session disappears, heartbeat timeout marks the attempt `interrupted`; retry creates a new attempt. Do not silently resume an old attempt or overwrite its evidence.

## 4. Status and progress

Attempt statuses: `queued`, `running`, `cancel_requested`, `succeeded`, `failed`, `cancelled`, `interrupted`.

Every update contains `run_id`, `attempt_id`, `spec_hash`, monotonic `sequence`, `occurred_at`, status, optional bounded progress, and optional safe failure. Duplicate/out-of-order sequence values are ignored or rejected. Progress fields: stage, completed, total, unit, safe message. Never send secrets or raw data samples.

Experiment status is an aggregate: queued until first attempt starts; running while an attempt runs; succeeded when an accepted attempt succeeds; failed when the current attempt fails terminally; cancelled when explicitly cancelled. A retry returns experiment to queued while preserving earlier attempts.

## 5. Result and failure contracts

A successful result includes matching run/attempt/spec hash; dataset revision and validation report; preprocessing/model configuration; seed, code revision, library versions, device, duration; accuracy, macro precision/recall/F1, per-class metrics, confusion matrix; artifact manifest; completed timestamp; result schema version.

Failure fields: `code`, `category`, `retryable`, `safe_message`, optional stage/diagnostic reference. Categories: validation (no retry), integrity (no retry), resource_exhausted (retry only with changed safe resource settings), transient_io (bounded retry), cancelled (terminal), internal (bounded retry after attempt evidence). Never return stack traces, credentials, environment variables, or private URLs.

## 6. Cancellation, checkpoint, and artifacts

Worker checks cancellation after download/validation, between epochs, before evaluation, and before artifact publication. Checkpoints are optional; if enabled, they are private, checksummed, and bound to run/attempt. Restart creates a new attempt unless a compatible checkpoint is explicitly validated.

Artifact manifest entry: artifact_id, kind, format, content_type, size_bytes, sha256, storage_key, created_at, optional versioned metadata. Deterministic keys include run ID, attempt ID, and artifact kind. Overwrite is prohibited except verified same-checksum idempotent upload. R2 remains private; API grants short-lived access only after owner authorization.

## 7. Acceptance tests for Phase 5–9

- Valid spec accepted; unknown fields/model family, invalid split, bad seed rejected.
- Same idempotency key/payload replays; changed payload returns 409.
- Missing approval, wrong workflow state, or paid mode disabled blocks dispatch.
- Official test-set leakage rejected.
- Expired/replayed credential and cross-attempt access rejected.
- Duplicate/out-of-order status updates handled safely.
- Stale attempt or mismatched spec hash result rejected.
- Missing/non-finite metrics or checksum mismatch prevents success.
- Worker interruption preserves attempt history; retry creates a new attempt.
- Artifact URLs are private, short-lived, and owner-authorized.
