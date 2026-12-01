# Phase 4 — Agent and Tool Contracts

**Status:** Final design baseline for owner review  
**Runtime provider:** Disabled; provider-neutral interface only  
**Contract version:** `1.0`

## 1. Common task and response envelopes

Task envelope fields: schema_version, task_id, workflow_id, correlation_id, role, objective, authorized context_refs, server-issued allowed_tools, deadline_at, and limits (max_tool_calls, max_duration_seconds, max_tokens, max_cost_inr). Context references resolve server-side; secrets and full dataset contents are never placed in prompts. Zero token/cost limit means runtime AI is disabled.

Response envelope fields: schema_version, task_id, status (`completed|needs_input|blocked|failed`), summary, structured_output, evidence_refs, proposed_next_steps, warnings, errors, nullable provider/model/usage. A blocked/failed response cannot advance a workflow. Evidence refs must resolve to persisted deterministic outputs or source records.

## 2. Initial roles

| Role | Responsibility | Permission boundary |
|---|---|---|
| Planner | Produce ordered plan/dependencies/expected outputs | Read project/dataset; propose only |
| Dataset analyst | Interpret validation report and safe preprocessing suggestions | Read registry/report only |
| Experiment planner | Propose baseline/CNN configs and evaluation protocol | Validate proposed run spec; cannot dispatch |
| Result reviewer | Explain persisted metrics, limitations, anomalies | Read-only; cannot edit metrics |
| Orchestrator | Request next allowed transition/action | Calls policy service; cannot bypass it |

MLOps/deployment planning may create proposals only; provisioning and publication remain owner-controlled.

## 3. Tool registry

Every tool defines stable ID/version, JSON Schema input/output, allowed roles, required scopes, allowed workflow states, timeout/retry, idempotency, audit/redaction, and deterministic implementation.

| Tool ID | Allowed roles | Effect |
|---|---|---|
| `project.get` | all read roles | Read |
| `dataset.get_registry` | planner, dataset analyst, experiment planner | Read |
| `dataset.validate` | orchestrator | Deterministic validation |
| `report.get_validation` | dataset analyst, reviewer | Read |
| `workflow.propose_plan` | planner | Proposal only |
| `workflow.request_approval` | orchestrator | Creates pending approval |
| `run.validate_spec` | experiment planner, orchestrator | Validation only |
| `run.submit` | orchestrator | Requests owner-gated manual dispatch |
| `run.get_status` | all read roles | Read |
| `evaluation.get_metrics` | result reviewer | Read |
| `artifact.create_report` | result reviewer | Creates report artifact from persisted refs |

No `shell.exec`, arbitrary Python, unrestricted HTTP, arbitrary SQL, or raw filesystem tool exists.

## 4. Permission evaluation

Every call requires: registered/enabled tool; explicitly allowed role; permitted workflow state; server-verified owner/resource scope; strict schema/business validation; budget permission; matching unexpired owner approval where required; and valid idempotency. Server policy is authoritative. Model-supplied roles, tool names, permissions, or approval claims are untrusted.

## 5. Approval lifecycle

```mermaid
stateDiagram-v2
  [*] --> pending
  pending --> approved: owner approves exact payload hash
  pending --> rejected: owner rejects
  pending --> expired: expiry
  pending --> cancelled: workflow cancelled
  approved --> consumed: action dispatched atomically
  approved --> expired: expiry before dispatch
  rejected --> [*]
  expired --> [*]
  cancelled --> [*]
  consumed --> [*]
```

Approval binds action type, canonical payload SHA-256, workflow, requester, and expiry. It is one-time and consumed atomically with the consequential action. Payload changes require new approval. Agents and service identities cannot approve or consume approvals.

## 6. Provider boundary

Interface: `generate_structured(task, schema, limits) -> validated response`. Adapters implement timeout, bounded retry, parsing, schema validation, usage reporting, and safe error mapping. Default `DisabledProvider` returns structured `provider_disabled` without network calls. No runtime provider/key is selected in Phase 4 or required in Phase 5.

## 7. Audit and security

Treat model output, tool output, retrieved content, and objectives as untrusted. Validate generated output before state changes. Record task/role/tool ID+version, input/output hashes, outcome, duration, and redacted error category. Do not log full prompts by default. Agent-generated content cannot change permissions, budget limits, or approval requirements. Invocation metadata is not proof that deterministic execution succeeded; persisted tool results are authoritative.
