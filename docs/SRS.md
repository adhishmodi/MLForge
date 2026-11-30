# Software Requirements Specification (SRS)

**Version:** 0.1.0 — proposed  
**Status:** Phase 1 review baseline

## 1. Purpose

This document defines the initial functional and non-functional requirements for MLForge. Requirements are scoped to a single-user, Fashion-MNIST-focused first release.

## 2. Product perspective

MLForge consists of a web application, API/backend, workflow orchestrator, specialized agent interfaces, deterministic ML workers, and persistent metadata/artifact storage. Cloud compute may be ephemeral and separate from the always-on application services.

## 3. User roles

- **Owner:** creates projects, starts workflows, configures providers, approves gated actions, and manages data/artifacts.
- **Agent/service identity:** performs only explicitly authorized tasks through scoped tools; it is not a human user and must not bypass owner permissions.

Multi-user authorization is not required for the initial release but the design should not make it impossible later.

## 4. Functional requirements

Priority: P0 = required for first vertical slice; P1 = desirable after the slice; P2 = future.

### Projects and workflows

- FR-001 (P0): The owner can create, view, update, and archive an ML project.
- FR-002 (P0): The owner can submit an objective and select the registered Fashion-MNIST dataset.
- FR-003 (P0): The orchestrator creates a structured plan with ordered steps, inputs, expected outputs, and required tools.
- FR-004 (P0): A workflow has explicit states: queued, planning, awaiting_approval, running, succeeded, failed, cancelled.
- FR-005 (P0): The owner can inspect workflow steps, status, logs, and outputs.
- FR-006 (P1): The owner can cancel a running workflow safely.

### Dataset management

- FR-007 (P0): The system maintains a dataset registry containing source, version/retrieval identifier, license/attribution, format, expected dimensions, and integrity metadata.
- FR-008 (P0): The runtime downloads Fashion-MNIST directly from a configured upstream source; manual Drive upload is not required.
- FR-009 (P0): The data validator checks file integrity, sample counts, image dimensions, label range, data types, and split separation.
- FR-010 (P0): The system records dataset provenance and preprocessing configuration for every run.
- FR-011 (P1): The system may cache verified dataset files in runtime-local cache storage; cache loss must not prevent recovery by re-download.

### Machine-learning pipeline

- FR-012 (P0): The system provides a deterministic baseline image classifier.
- FR-013 (P0): The system provides a compact CNN experiment that can run on CPU.
- FR-014 (P0): Training parameters, random seeds, framework versions, and dataset version are recorded.
- FR-015 (P0): The pipeline preserves the official test split for final evaluation only.
- FR-016 (P0): The evaluator calculates accuracy, macro precision, macro recall, macro F1, per-class metrics, and a confusion matrix.
- FR-017 (P0): The system compares runs using the same documented evaluation protocol.
- FR-018 (P1): The system supports optional GPU execution without making it a requirement.

### Agents and AI

- FR-019 (P0): Agents communicate through typed task inputs and outputs defined by contracts.
- FR-020 (P0): Agent tool access is restricted by role and workflow state.
- FR-021 (P0): Agents may propose plans and interpret results; deterministic services own data validation, model execution, metric calculation, and persistence.
- FR-022 (P0): The system records agent identity, model/provider metadata where available, tool calls, outcomes, and errors, excluding secrets.
- FR-023 (P0): Actions with external side effects or material cost require owner approval.
- FR-024 (P1): Runtime model providers can be switched through adapters without changing agent business logic.

### Results and artifacts

- FR-025 (P0): The system stores run metadata, configurations, metrics, status, and artifact references.
- FR-026 (P0): The owner can inspect and compare experiment results.
- FR-027 (P0): Artifacts are stored outside Git and referenced by durable identifiers/URIs.
- FR-028 (P1): The system supports retention policies and artifact cleanup.

### Operations

- FR-029 (P0): The system exposes health/readiness checks and structured application logs.
- FR-030 (P0): The system records usage/cost estimates for paid model or infrastructure calls when data is available.
- FR-031 (P0): The system enforces a configurable monthly budget ceiling and blocks or requests approval before exceeding it.
- FR-032 (P1): The owner can export a run report in a portable format.

## 5. Non-functional requirements

- NFR-001 Reliability: workflow steps must be idempotent where practical and recoverable after worker interruption.
- NFR-002 Reproducibility: each run records seeds, dataset provenance, code revision, parameters, and dependency versions.
- NFR-003 Performance: the baseline workflow must be designed for CPU execution and modest memory use; exact time targets will be established by measurement.
- NFR-004 Cost: target paid spend must not exceed ₹500/month without explicit owner approval.
- NFR-005 Security: secrets are never committed or logged; all external tools use least-privilege credentials.
- NFR-006 Observability: workflow state transitions, step durations, failures, and tool invocations are inspectable.
- NFR-007 Maintainability: provider, orchestration, ML, and persistence concerns are separated behind interfaces.
- NFR-008 Portability: development and ML execution must work through cloud environments; no local-only dependency.
- NFR-009 Accessibility: the UI should support keyboard navigation, clear labels, and responsive layouts.
- NFR-010 Data integrity: the official test set must not leak into training or model selection.
- NFR-011 Safety: generated code is not executed with unrestricted host access; tools are allowlisted and validated.
- NFR-012 Privacy: do not send dataset contents or user secrets to an AI provider unless required, disclosed, and approved.

## 6. External interface requirements

- Web UI communicates with backend APIs over HTTPS.
- Backend communicates with persistence, artifact storage, job execution, and optional model-provider APIs.
- ML worker receives a validated run specification and returns structured status, metrics, and artifact references.
- AI provider integrations are optional and replaceable.

## 7. Acceptance criteria for first vertical slice

1. Owner creates a Fashion-MNIST experiment.
2. System downloads data to cloud runtime and validates integrity and schema.
3. A seeded train/validation split is created without altering the official test set.
4. Baseline and compact CNN can train on CPU.
5. Evaluation reports required classification metrics and confusion matrix.
6. Run configuration, provenance, metrics, and artifact references persist after compute ends.
7. A result-review agent can summarize outputs without changing measured metrics.
8. Workflow events and failures are visible.
9. Budget and approval controls are exercised in tests.
10. No dataset binaries or credentials are committed to Git.

## 8. Exclusions and open questions

- Exact hosting provider and free-tier quotas remain subject to Phase 3 verification.
- Exact runtime model provider and model selection remain open.
- Exact database and artifact retention limits remain open until cost validation.
- Authentication strategy is to be selected before public deployment.
