# API Specification

**Status:** Initial logical contract; exact schemas and versioned OpenAPI definitions will be implemented later.

## 1. API conventions

- Base path: `/api/v1`.
- JSON request and response bodies unless explicitly documented.
- HTTPS outside local/test environments.
- Authentication required for project and workflow operations.
- UUID identifiers.
- UTC ISO-8601 timestamps.
- Standard error envelope: `{ "error": { "code": "...", "message": "...", "request_id": "..." } }`.
- Validate all request bodies and enforce ownership/authorization on every resource.

## 2. Initial endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Liveness |
| GET | `/ready` | Dependency readiness |
| GET | `/api/v1/projects` | List owner projects |
| POST | `/api/v1/projects` | Create project |
| GET | `/api/v1/projects/{project_id}` | Project details |
| PATCH | `/api/v1/projects/{project_id}` | Update project metadata |
| GET | `/api/v1/datasets` | List registered datasets |
| GET | `/api/v1/datasets/{dataset_id}` | Dataset metadata and provenance |
| POST | `/api/v1/workflows` | Create workflow from objective and dataset |
| GET | `/api/v1/workflows/{workflow_id}` | Workflow state and summary |
| GET | `/api/v1/workflows/{workflow_id}/events` | Workflow event history |
| POST | `/api/v1/workflows/{workflow_id}/approvals` | Approve/reject a pending action |
| GET | `/api/v1/experiments/{experiment_id}` | Experiment configuration and status |
| GET | `/api/v1/experiments/{experiment_id}/metrics` | Metrics and per-class results |
| GET | `/api/v1/experiments/{experiment_id}/artifacts` | Artifact metadata and authorized links |

## 3. Create workflow request (conceptual)

```json
{
  "project_id": "uuid",
  "objective": "Classify Fashion-MNIST clothing images",
  "dataset_id": "fashion-mnist",
  "experiment_preferences": {
    "include_baseline": true,
    "include_cnn": true,
    "compute_preference": "cpu",
    "random_seed": 42
  }
}
```

The server must validate dataset availability and supported options. The example is illustrative; final field names and schema versions are established in code and OpenAPI.

## 4. Workflow response (conceptual)

```json
{
  "id": "uuid",
  "status": "planning",
  "created_at": "2026-01-01T00:00:00Z",
  "steps": [],
  "approval_required": false
}
```

## 5. Error and status behavior

- 400: malformed request or invalid option.
- 401: unauthenticated.
- 403: authenticated but unauthorized.
- 404: resource not found or not visible to caller.
- 409: conflicting state or idempotency conflict.
- 422: schema or business-rule validation failure.
- 429: rate or budget limit reached.
- 500: unexpected server failure with a request ID; do not expose stack traces.

## 6. Long-running workflow behavior

Workflow creation returns promptly with a workflow ID. Clients poll workflow state/events initially. Server-sent events or WebSockets may be considered later if justified. The API must not hold an HTTP request open for model training.

## 7. Approval semantics

Approval is bound to a specific action payload/version, requester, expiry, and workflow. If the action changes after approval, the prior approval is invalid. Rejecting or expiring an approval must prevent the action from running.
