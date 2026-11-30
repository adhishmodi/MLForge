# Architecture Decision Log

This file records accepted and proposed project decisions. A decision marked **Proposed** is not final until the owner approves it.

## ADR-001 — Documentation-first workflow

- **Status:** Proposed for owner approval
- **Decision:** Define requirements, architecture, agent boundaries, data model, API, security, testing, and deployment before application implementation.
- **Reason:** Prevent parallel AI collaborators from implementing conflicting assumptions.
- **Consequence:** Implementation tasks must reference reviewed documents and acceptance criteria.

## ADR-002 — Fashion-MNIST as the first benchmark

- **Status:** Selected by project owner; source verification remains a Phase 2 task
- **Decision:** Use Fashion-MNIST as the sole initial benchmark.
- **Reason:** Small image dataset with ten classes, suitable for baseline and compact CNN workflows.
- **Consequence:** First vertical slice focuses on image classification; other datasets are deferred.

## ADR-003 — Cloud-only development and execution

- **Status:** Project constraint
- **Decision:** Do not require local development or manual Google Drive dataset upload. Download benchmark data directly in the cloud execution environment.
- **Reason:** Keep the workflow accessible through cloud tools and avoid manual dataset management.
- **Consequence:** Runtime storage is ephemeral; metadata and artifacts must be persisted separately.

## ADR-004 — CPU-first, GPU-optional

- **Status:** Proposed baseline
- **Decision:** Every required ML workflow must have a CPU path. GPU is an optional acceleration.
- **Reason:** Free GPU availability is variable and the monthly budget is limited.
- **Consequence:** Keep models and batch sizes modest; measure performance before optimizing.

## ADR-005 — Deterministic execution behind agent interfaces

- **Status:** Proposed baseline
- **Decision:** Agents plan, coordinate, and interpret. Deterministic services validate data, train models, calculate metrics, and persist results.
- **Reason:** Improve reproducibility, testability, and safety.
- **Consequence:** Agents use typed, allowlisted tools instead of unrestricted execution.

## ADR-006 — GitHub as shared source of truth

- **Status:** Project workflow constraint
- **Decision:** Issues, branches, PRs, reviewed docs, and code in GitHub are authoritative for collaboration among ChatGPT, Gemini, and DeepSeek Harness.
- **Reason:** Assistants do not share all conversational context automatically.
- **Consequence:** Task handoffs must be written down and overlapping edits coordinated.

## ADR-007 — ₹500/month target budget

- **Status:** Project constraint
- **Decision:** Keep total paid operating spend at or below ₹500/month unless the owner explicitly approves a change.
- **Reason:** Ensure the project remains affordable.
- **Consequence:** Verify live pricing and quotas before provisioning; paid paths are disabled by default until approved.

## ADR-008 — Modular monolith before distributed services

- **Status:** Proposed baseline
- **Decision:** Begin with a modular backend and isolated ML worker interface; defer microservices, Kubernetes, vector databases, and distributed queues.
- **Reason:** Reduce operational cost and complexity while validating the product.
- **Consequence:** Keep module boundaries clean so components can be separated later if justified.
