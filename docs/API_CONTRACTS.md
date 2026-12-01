# Phase 4 — API Contracts

**Status:** Draft for owner review  
**Base path:** `/api/v1`  
**Transport:** HTTPS + JSON; UTC ISO-8601 timestamps; UUID resource IDs.

## 1. Conventions

- All resource endpoints require authenticated owner context except `/health` and `/ready`.
- Every query is scoped to the authenticated owner; inaccessible resources return 404 to avoid leaking existence.
- Request bodies reject unknown fields unless a versioned extension object explicitly permits them.
- List endpoints use cursor pagination: `limit` (default 20, max 100) and opaque `cursor`; response contains `items` and nullable `next_cursor`.
- Mutating create/dispatch/approval endpoints accept `Idempotency-Key`. Reuse with the same normalized payload returns the original result; reuse with a different payload returns 409.
- Error envelope: `{"error":{"code":"...","message":"...","request_id":"uuid","details":[]}}`. Details contain field paths and safe validation messages only.
- OpenAPI is generated from FastAPI/Pydantic models. Contract tests must assert status, response schema, and examples.

## 2. Resource endpoints

| Method | Path | Purpose | Expected success |
|---|---|---|---|
| GET | `/health` | Process liveness | 200 |
| GET | `/ready` | Required dependency readiness | 200/503 |
| GET/POST | `/api/v1/projects` | List/create projects | 200/201 |
| GET/PATCH/DELETE | `/api/v1/projects/{project_id}` | Read/update/archive project | 200/200/204 |
| GET | `/api/v1/datasets` | List registered datasets | 200 |
| GET | `/api/v1/datasets/{dataset_id}` | Dataset definition and provenance | 200 |
| POST | `/api/v1/workflows` | Create workflow | 202 |
| GET | `/api/v1/workflows/{workflow_id}` | Workflow detail and current state | 200 |
| GET | `/api/v1/workflows/{workflow_id}/steps` | Ordered step list | 200 |
| GET | `/api/v1/workflows/{workflow_id}/events` | Cursor-paginated event history | 200 |
| POST | `/api/v1/workflows/{workflow_id}/cancel` | Request cooperative cancellation | 202 |
| GET | `/api/v1/approvals` | List pending/previous owner approvals | 200 |
| POST | `/api/v1/approvals/{approval_id}/decision` | Approve/reject a pending action | 200 |
| GET | `/api/v1/experiments/{experiment_id}` | Run/experiment summary | 200 |
| GET | `/api/v1/experiments/{experiment_id}/metrics` | Immutable evaluation metrics | 200 |
| GET | `/api/v1/experiments/{experiment_id}/artifacts` | Authorized artifact metadata | 200 |
| POST | `/api/v1/experiments/{experiment_id}/artifacts/{artifact_id}/download` | Create short-lived download URL | 200 |

Project delete is implemented as archive/soft-delete; physical deletion and retention behavior remain owner-review items. No endpoint exposes direct database/object-store credentials.

## 3. Core schemas

### ProjectCreate

```json
{
  "name": "Fashion-MNIST baseline",
  "description": "Optional project description"
}
```

Constraints: name 1–120 characters after trimming; description max 2,000; reject blank names.

### WorkflowCreate

```json
{
  "project_id": "UUID",
  "objective": "Compare a baseline classifier and compact CNN on Fashion-MNIST",
  "dataset_id": "fashion-mnist",
  "run_preferences": {
    "include_baseline": true,
    "include_cnn": true,
    "compute": "cpu",
    "seed": 42
  },
  "contract_version": "1.0"
}
```

Constraints:
- objective 10–2,000 characters;
- dataset must be registered and enabled;
- at least one model family selected;
- compute is `cpu` or `auto`; `auto` must fall back to CPU;
- seed is integer 0–2,147,483,647;
- official test split is not configurable as training/validation input.

### Workflow response

```json
{
  "id": "UUID",
  "project_id": "UUID",
  "status": "queued",
  "created_at": "2026-11-30T12:00:00Z",
  "contract_version": "1.0",
  "approval_required": false,
  "current_attempt": 1
}
```

### ApprovalDecision

```json
{
  "decision": "approved",
  "action_hash": "sha256:...",
  "reason": "Reviewed the proposed action"
}
```

The decision is valid only when approval is pending, requester is not the approver (for future multi-actor support), action hash matches, and expiry has not passed. In the single-owner release, the authenticated owner is the only human approver; agents and service identities cannot approve.

### Artifact metadata

```json
{
  "id": "UUID",
  "experiment_id": "UUID",
  "kind": "model_weights",
  "format": "safetensors",
  "size_bytes": 12345,
  "sha256": "hex-digest",
  "created_at": "2026-11-30T12:00:00Z",
  "download_available": true
}
```

The API returns metadata, never a permanent public object URL. Download URLs are short-lived and authorization-checked.

## 4. Status and error semantics

| HTTP | Error code | Meaning |
|---|---|---|
| 400 | `malformed_request` | Invalid JSON or malformed header |
| 401 | `unauthenticated` | No valid session/token |
| 403 | `forbidden` | Authenticated but action not permitted |
| 404 | `not_found` | Missing or not visible to owner |
| 409 | `conflict` | Invalid state transition or idempotency conflict |
| 410 | `expired` | Approval or temporary resource expired |
| 422 | `validation_error` | Schema/business validation failure |
| 429 | `rate_or_budget_limited` | Rate or budget guard blocked operation |
| 500 | `internal_error` | Unexpected error; include request ID only |
| 503 | `dependency_unavailable` | Readiness dependency unavailable |

Never expose stack traces, SQL text, secret values, provider raw error payloads, or private storage paths.

## 5. Workflow event contract

Every event contains `id`, `workflow_id`, optional `step_id`, `sequence`, `event_type`, `occurred_at`, `actor_type`, optional `actor_id`, `payload`, and `schema_version`.

Initial event types: `workflow.created`, `workflow.planning_started`, `workflow.plan_proposed`, `approval.requested`, `approval.decided`, `workflow.running`, `step.started`, `step.progress`, `step.succeeded`, `step.failed`, `workflow.cancel_requested`, `workflow.succeeded`, `workflow.failed`, `workflow.cancelled`, `attempt.interrupted`, `attempt.retried`.

Events are append-only and ordered by per-workflow sequence. Consumers must tolerate duplicate delivery and use event IDs/sequence to deduplicate.

## 6. Long-running work

Workflow creation returns 202 and a workflow resource. Clients initially poll workflow detail and events; SSE/WebSocket is deferred. Training never runs inside the HTTP request lifecycle. Worker dispatch is a separate application operation with its own idempotency key and attempt ID.

## 7. OpenAPI acceptance

Phase 5 must:
1. Generate `/openapi.json` from FastAPI models.
2. Validate the generated document against the reviewed endpoint/schema contract.
3. Add positive and negative contract tests for every P0 operation.
4. Verify authentication, owner scoping, error envelopes, pagination, and idempotency behavior.
