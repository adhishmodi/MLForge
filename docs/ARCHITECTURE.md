# System Architecture

**Status:** Proposed logical architecture — implementation may refine it through reviewed ADRs.

## 1. Architecture principles

- Separate planning/reasoning from deterministic execution.
- Use explicit contracts between orchestrator, agents, tools, and workers.
- Treat cloud compute as ephemeral.
- Persist workflow metadata and artifacts independently of worker lifetime.
- Make AI providers and execution environments replaceable.
- Require human approval for consequential actions.
- Start with a modular monolith plus an isolated worker boundary; avoid premature microservices.

## 2. Logical components

1. **Web client:** project management, workflow creation, live status, logs, metrics, and artifact views.
2. **API service:** authentication, validation, project/run endpoints, and authorization.
3. **Workflow orchestrator:** plans and schedules workflow steps, enforces state transitions, retries, and approvals.
4. **Agent runtime:** invokes role-specific agents through provider adapters and typed contracts.
5. **Tool registry:** exposes allowlisted operations such as dataset inspection, training, evaluation, and report generation.
6. **ML execution worker:** performs deterministic download, validation, preprocessing, training, and evaluation.
7. **Persistence layer:** relational metadata for projects, runs, tasks, events, metrics, and artifact references.
8. **Artifact store:** stores model weights, plots, reports, and optional cached dataset artifacts; never Git.
9. **Observability and budget service:** structured logs, workflow events, usage records, and budget enforcement.

## 3. High-level flow

```mermaid
flowchart TD
    U[Owner / Web UI] --> API[Backend API]
    API --> ORCH[Workflow Orchestrator]
    ORCH --> APPROVAL{Approval required?}
    APPROVAL -->|Yes| HUMAN[Owner approval]
    HUMAN -->|Approved| AGENTS[Agent Runtime]
    APPROVAL -->|No| AGENTS
    AGENTS --> TOOLS[Allowlisted Tool Registry]
    TOOLS --> WORKER[ML Execution Worker]
    WORKER --> DATA[Dataset source / runtime cache]
    WORKER --> STORE[Artifact Store]
    WORKER --> DB[(Metadata Database)]
    AGENTS --> DB
    ORCH --> EVENTS[Workflow Events / Logs]
    EVENTS --> API
    DB --> API
    STORE --> API
```

## 4. Workflow lifecycle

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> planning
    planning --> awaiting_approval
    planning --> running
    awaiting_approval --> running: approved
    awaiting_approval --> cancelled: rejected
    running --> succeeded
    running --> failed
    running --> cancelled
    failed --> queued: explicit retry
    succeeded --> [*]
    cancelled --> [*]
```

Every transition is validated by the orchestrator and written to an append-only event history. A retry creates a new attempt or run revision; it must not silently overwrite prior results.

## 5. ML experiment flow

1. Create run specification containing dataset ID, task, seed, split strategy, model configuration, and resource preference.
2. Resolve the registered dataset source and retrieve data into ephemeral worker storage.
3. Verify checksum when available, file format, counts, dimensions, labels, and split integrity.
4. Preprocess using a versioned pipeline.
5. Train a baseline model.
6. Train a compact CNN with CPU-compatible defaults; optional GPU is selected only when available and permitted.
7. Evaluate both models on the same untouched test split.
8. Persist metrics, configuration, code revision, environment versions, logs, and artifact references.
9. Ask the result-review agent to interpret persisted results; it cannot alter metric values.

## 6. Agent control plane vs execution plane

**Control plane:** planning, task decomposition, provider selection, approvals, orchestration, audit events.

**Execution plane:** deterministic dataset and ML tools, worker processes, artifact handling, and metric computation.

AI-generated code must not receive unrestricted shell, filesystem, network, or credential access. For the first release, agents call predefined tools rather than writing and executing arbitrary programs.

## 7. Failure and recovery

- Worker interruption: mark attempt interrupted, preserve completed metadata, and allow an explicit retry.
- Duplicate request: use idempotency keys for workflow creation and tool operations where appropriate.
- Provider timeout: bounded retry with backoff; record provider and error category.
- Dataset download failure: fail with source and retry diagnostics; do not silently substitute a different dataset.
- Artifact upload failure: mark run incomplete and retry upload without falsely reporting success.
- Budget threshold: stop optional paid calls and require approval before further spend.

## 8. Initial deployment topology

- Web/API: persistent cloud application host.
- Database: managed PostgreSQL or a verified low-cost alternative.
- ML worker: on-demand cloud notebook/runtime (initially Colab) or another approved ephemeral runner.
- Artifact storage: provider storage with a verified free allowance and lifecycle limits.
- Model APIs: optional, behind provider adapters and budget controls.

Colab is an execution environment, not the permanent API host or workflow scheduler. Free-tier availability and limits are variable and must be rechecked before implementation.

## 9. Architectural boundaries

The first release does not require Kubernetes, distributed GPU scheduling, microservices, a vector database, or a complex message broker. Introduce these only when measured requirements justify them.
