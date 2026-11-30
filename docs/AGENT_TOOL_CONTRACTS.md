# Phase 4 — Agent and Tool Contracts

**Status:** Draft for owner review  
**Runtime provider:** Disabled initially; provider-neutral interface only  
**Contract version:** `1.0`

## 1. Common agent task envelope

```json
{
  "schema_version": "1.0",
  "task_id": "UUID",
  "workflow_id": "UUID",
  "correlation_id": "UUID",
  "role": "planner",
  "objective": "Prepare a Fashion-MNIST experiment plan",
  "context_refs": [],
  "allowed_tools": ["dataset.get_registry"],
  "deadline_at": "2026-11-30T13:00:00Z",
  "limits": {
    "max_tool_calls": 5,
    "max_duration_seconds": 60,
    "max_tokens": 0,
    "max_cost_inr": 0
  }
}
```

Context references resolve to authorized server-side records. Do not put secrets or full dataset contents in the prompt. A zero token/cost limit means runtime AI is disabled.

## 2. Common response envelope

```json
{
  "schema_version": "1.0",
  "task_id": "UUID",
  "status": "completed",
  "summary": "Plan prepared from registered dataset metadata",
  "structured_output": {},
  "evidence_refs": [],
  "proposed_next_steps": [],
  "warnings": [],
  "errors": [],
  "provider": null,
  "model": null,
  "usage": null
}
```

Statuses: `completed`, `needs_input`, `blocked`, `failed`. A response with `failed` or `blocked` cannot advance the workflow. Evidence references must resolve to persisted tool outputs or source records.

## 3. Initial role contracts

| Role | Input | Structured output | Permissions |
|---|---|---|---|
| Planner | objective, project, dataset registry | ordered plan steps, dependencies, expected outputs, approval flags | read project/dataset; propose plan |
| Dataset analyst | dataset revision + validation report ref | findings, failed checks, safe preprocessing suggestions | read registry/report only |
| Experiment planner | task, split policy, resource limits | baseline/CNN configs and evaluation protocol | propose validated run specs; no execution |
| Result reviewer | persisted run/metrics/artifact refs | evidence-backed summary, limitations, anomalies | read-only |
| Orchestrator | validated plan and current workflow | next permitted transition/action proposal | transition workflow through policy service only |

MLOps/deployment planning is deferred; it may create a proposal but cannot provision or publish.

## 4. Tool registry

Each tool registration contains:
- stable `tool_id` and semantic version;
- description and JSON Schema/Pydantic input/output;
- allowed agent roles;
- required permission scopes;
- workflow states in which it may run;
- timeout and retry policy;
- idempotency classification;
- audit/redaction policy;
- deterministic implementation reference.

Initial allowlist:

| Tool ID | Input | Allowed roles | Side effect |
|---|---|---|---|
| `project.get` | project ID | all read roles | read |
| `dataset.get_registry` | dataset slug | planner, dataset analyst, experiment planner | read |
| `dataset.validate` | registered dataset revision ID | orchestrator only | deterministic execution |
| `report.get_validation` | validation report ID | dataset analyst, reviewer | read |
| `workflow.propose_plan` | validated plan schema | planner | proposal only |
| `workflow.request_approval` | action type + canonical payload | orchestrator | creates pending approval |
| `run.validate_spec` | run specification | experiment planner, orchestrator | validation only |
| `run.submit` | validated run spec + idempotency key | orchestrator | dispatch; approval/state checked |
| `run.get_status` | run/attempt ID | all read roles | read |
| `evaluation.get_metrics` | experiment ID | result reviewer | read |
| `artifact.create_report` | report input refs | result reviewer | writes report artifact |

No `shell.exec`, arbitrary Python, unrestricted HTTP, arbitrary SQL, or raw filesystem tool is registered.

## 5. Permission evaluation

A tool call is permitted only if all conditions hold:
1. Tool is registered and enabled.
2. Agent role is explicitly allowed.
3. Workflow is in an allowed state.
4. Caller has the required project/resource scope.
5. Input passes strict schema and business validation.
6. Budget policy permits the operation.
7. Required owner approval exists and matches the canonical action hash.
8. Idempotency policy permits this invocation.

The server evaluates permissions on every call; model-supplied role/tool names are never trusted as authorization.

## 6. Approval lifecycle

```mermaid
stateDiagram-v2
  [*] --> pending
  pending --> approved: owner approves matching action hash
  pending --> rejected: owner rejects
  pending --> expired: expiry reached
  pending --> cancelled: workflow cancelled
  approved --> consumed: one-time action dispatched
  approved --> expired: expiry reached before dispatch
  rejected --> [*]
  expired --> [*]
  cancelled --> [*]
  consumed --> [*]
```

Approval binds to action type, canonical payload hash, requester, workflow, and expiry. Approval is one-time and consumed atomically with dispatch. Any payload change requires a new approval. Agents cannot approve or consume approval on behalf of the owner.

## 7. Provider adapter boundary

Define an interface such as `generate_structured(task, schema, limits) -> validated response`. Provider adapters must implement timeout, bounded retry, response parsing, schema validation, usage reporting, and safe error mapping. The default adapter is `DisabledProvider`, which returns a structured `provider_disabled` result without network calls. No runtime provider or key is selected in Phase 4.

## 8. Security and audit

- Treat all model output, tool output, retrieved content, and user objectives as untrusted.
- Validate model-generated structured output before state changes.
- Record task, role, tool ID/version, input/output hashes, outcome, duration, and redacted error category.
- Do not log full prompts by default; retain only minimum redacted context needed for debugging.
- Never allow agent-generated content to alter permission scopes, budget limits, or approval requirements.
- Agent invocation records do not prove a deterministic action succeeded; only tool result records do.
