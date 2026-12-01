# Phase 4 — API Contracts

**Status:** Owner-approved; implementation is tracked in Phase 5 PR #9  
**Base path:** `/api/v1` (health endpoints are root-level)  
**Transport:** HTTPS + JSON; UTC ISO-8601 timestamps; UUID resource IDs.

## 1. Global conventions

- All project/workflow/experiment routes require a valid Supabase Auth JWT. The API validates signature, issuer, audience, expiry, and `sub`; only configured `MLFORGE_OWNER_SUBJECT` is authorized in the single-owner release.
- Every resource query is scoped to the owner. Inaccessible resources return 404.
- Reject unknown request fields. JSON extension points must be explicitly versioned.
- Cursor pagination: `limit` default 20, maximum 100; opaque `cursor`; response `{items, next_cursor}`.
- Create/dispatch/approval mutations accept `Idempotency-Key`. Same key + same normalized body replays the original response; same key + different body returns 409.
- Error envelope: `{"error":{"code":"...","message":"...","request_id":"UUID","details":[]}}`. Details contain safe field paths/messages only.
- Pydantic models generate OpenAPI. Examples here become positive/negative contract fixtures.

## 2. Endpoint inventory

| Method | Path | Purpose | Success |
|---|---|---|---|
| GET | `/health` | Liveness; no dependency checks | 200 |
| GET | `/ready` | Required dependency readiness | 200/503 |
| GET/POST | `/api/v1/projects` | List/create projects | 200/201 |
| GET/PATCH | `/api/v1/projects/{project_id}` | Read/update active project | 200 |
| POST | `/api/v1/projects/{project_id}/archive` | Reversible archive | 200 |
| POST | `/api/v1/projects/{project_id}/restore` | Restore archived project | 200 |
| GET | `/api/v1/datasets` | List enabled registered datasets | 200 |
| GET | `/api/v1/datasets/{dataset_id}` | Dataset definition/provenance | 200 |
| POST | `/api/v1/workflows` | Create workflow | 202 |
| GET | `/api/v1/workflows/{workflow_id}` | Workflow state/detail | 200 |
| GET | `/api/v1/workflows/{workflow_id}/steps` | Ordered steps | 200 |
| GET | `/api/v1/workflows/{workflow_id}/events` | Cursor-paginated events | 200 |
| POST | `/api/v1/workflows/{workflow_id}/cancel` | Request cooperative cancellation | 202 |
| POST | `/api/v1/workflows/{workflow_id}/dispatch` | Prepare one manual worker attempt/package | 202 |
| GET | `/api/v1/approvals` | List owner approvals | 200 |
| POST | `/api/v1/approvals/{approval_id}/decision` | Approve/reject pending action | 200 |
| GET | `/api/v1/experiments/{experiment_id}` | Experiment/run summary | 200 |
| GET | `/api/v1/experiments/{experiment_id}/metrics` | Immutable metrics | 200 |
| GET | `/api/v1/experiments/{experiment_id}/artifacts` | Authorized artifact metadata | 200 |
| POST | `/api/v1/experiments/{experiment_id}/artifacts/{artifact_id}/download` | Short-lived download URL | 200 |
| POST | `/api/v1/worker/attempts/{attempt_id}/status` | Worker-scoped status/heartbeat | 202 |
| POST | `/api/v1/worker/attempts/{attempt_id}/result` | Worker-scoped result manifest | 202 |

Worker endpoints require a short-lived credential bound to one attempt and accepted only for status/result operations. They do not accept the owner's Supabase token or expose owner routes.

## 3. Core payloads

### ProjectCreate

```json
{"name":"Fashion-MNIST baseline","description":"Optional"}
```

Name: 1–120 trimmed characters; description max 2,000; blank names rejected.

### WorkflowCreate

```json
{
  "project_id":"UUID",
  "objective":"Compare a baseline classifier and compact CNN on Fashion-MNIST",
  "dataset_slug":"fashion-mnist",
  "run_preferences":{"include_baseline":true,"include_cnn":true,"compute":"cpu","seed":42},
  "contract_version":"1.0"
}
```

Objective: 10–2,000 characters. Dataset slug must resolve to an enabled registry entry. At least one model family is required. Compute is `cpu` or `auto`; `auto` must fall back to CPU. Seed range is 0–2,147,483,647. The official test split is never configurable as train/validation input. Dataset revision is resolved server-side from the pinned registry; callers cannot override source checksums.

### Workflow response

```json
{"id":"UUID","project_id":"UUID","status":"queued","created_at":"2026-12-01T10:00:00Z","contract_version":"1.0","approval_required":false,"current_attempt":null}
```

### Manual dispatch response

```json
{"workflow_id":"UUID","experiment_id":"UUID","attempt_id":"UUID","status":"queued","spec_hash":"sha256:...","run_spec_download":"short-lived-authorized-reference","worker_credential":"returned-once","expires_at":"2026-12-01T10:15:00Z","dispatch_mode":"manual"}
```

The owner starts the pinned worker in Colab and supplies the one-time credential through a runtime secret/input, never notebook source or logs. Credential expires after 15 minutes, is single-attempt, and is revoked after terminal result/expiry. There is no durable queue. Reissuing a package requires a new attempt if the old one is expired/interrupted.

### ApprovalDecision

```json
{"decision":"approved","action_hash":"sha256:...","reason":"Reviewed the proposed action"}
```

The decision must match a pending, unexpired approval and exact payload hash. Only the authenticated owner can decide; agent/service identities cannot. Approval is consumed atomically by the consequential action.

### Artifact metadata

```json
{"id":"UUID","experiment_id":"UUID","kind":"model_weights","format":"safetensors","size_bytes":12345,"sha256":"hex-digest","created_at":"2026-12-01T10:00:00Z","download_available":true}
```

No permanent public object URL is returned. Download URLs are short-lived and owner-authorized.

## 4. Canonical status enums

- Workflow: `queued`, `planning`, `awaiting_approval`, `running`, `cancel_requested`, `succeeded`, `failed`, `cancelled`.
- Step: `pending`, `running`, `succeeded`, `failed`, `skipped`, `cancelled`.
- Experiment: `queued`, `running`, `succeeded`, `failed`, `cancelled`.
- Attempt: `queued`, `running`, `cancel_requested`, `succeeded`, `failed`, `cancelled`, `interrupted`.
- Approval: `pending`, `approved`, `rejected`, `expired`, `cancelled`, `consumed`.

Terminal states are immutable. A retry creates a new attempt; it does not reopen a terminal attempt.

## 5. Errors

| HTTP | Code | Meaning |
|---|---|---|
| 400 | `malformed_request` | Invalid JSON/header |
| 401 | `unauthenticated` | Missing/invalid/expired token |
| 403 | `forbidden` | Subject or action not permitted |
| 404 | `not_found` | Missing or not visible to owner |
| 409 | `conflict` | Invalid transition/idempotency conflict |
| 410 | `expired` | Approval/worker credential expired |
| 422 | `validation_error` | Schema/business validation failure |
| 429 | `rate_or_budget_limited` | Rate/budget guard blocked operation |
| 500 | `internal_error` | Unexpected failure; request ID only |
| 503 | `dependency_unavailable` | Readiness dependency unavailable |

Never expose stack traces, SQL, secret values, provider raw errors, or private storage paths.

## 6. Workflow event contract

Each event has `id`, `workflow_id`, optional `step_id`, per-workflow `sequence`, `event_type`, `occurred_at`, `actor_type`, optional `actor_id`, `payload`, and `schema_version`. Events are append-only. Consumers deduplicate by event ID/sequence.

Event types: `workflow.created`, `workflow.planning_started`, `workflow.plan_proposed`, `approval.requested`, `approval.decided`, `workflow.running`, `step.started`, `step.progress`, `step.succeeded`, `step.failed`, `workflow.cancel_requested`, `workflow.succeeded`, `workflow.failed`, `workflow.cancelled`, `attempt.interrupted`, `attempt.retried`.

## 7. Long-running work

Workflow creation returns 202 and a resource; clients poll detail/events. SSE/WebSocket is deferred. Training never runs inside HTTP. Dispatch is a separate owner-triggered operation; worker callback credentials are narrowly scoped.

## 8. API acceptance tests for Phase 5+

- Valid and invalid payloads; unknown-field rejection.
- Supabase JWT signature/issuer/audience/expiry and owner-subject allowlist.
- Owner scope and 404 non-disclosure.
- Pagination ordering and cursor tamper rejection.
- Idempotency replay and conflicting payload behavior.
- Legal/illegal state transitions and event atomicity.
- Expired/replayed worker credential rejection and worker endpoint scope.
- Approval missing/expired/altered-hash denial.
- Generated OpenAPI matches the examples and canonical enums.
