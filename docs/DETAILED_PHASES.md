# MLForge — Detailed Phase-by-Phase Implementation Plan

**Document type:** Execution roadmap  
**Status:** Planning baseline; future-phase choices remain subject to verification and owner approval  
**Current milestone:** Phase 5 application foundation in progress on PR #8; Phases 0–4 are complete  
**Project constraints:** Cloud-only development and execution; Fashion-MNIST; CPU-capable baseline; optional GPU only; no manual Google Drive dataset upload; ₹500/month maximum paid-spend target; GitHub is the source of truth; no unapproved merges, public releases, or paid-resource provisioning.

This document expands the checklist in [TASKS.md](TASKS.md) into actionable work packages, deliverables, dependencies, and acceptance gates. It does not silently approve a technology vendor, incur spending, or authorize deployment. Existing requirements and architecture documents remain authoritative where they are more specific.

## 1. Delivery principles applying to every phase

1. **Cloud-first:** All required development and execution paths must work through approved cloud tools. No task may require a local machine.
2. **Budget-first:** The total paid operating target is ₹500/month. Verify live pricing, free quotas, storage/egress limits, and regional availability at decision time. Paid services remain disabled until approved.
3. **CPU is the baseline:** Required training and tests must run on CPU. GPU is optional acceleration, never a dependency.
4. **One benchmark first:** Fashion-MNIST remains the only benchmark for the first vertical slice. Do not add datasets before the end-to-end workflow is proven.
5. **Deterministic execution:** Code validates data, preprocesses, trains, computes metrics, and persists records. Agents plan, coordinate, and explain through typed, allowlisted tools.
6. **Human control:** Owner approval is required for repository merges, public deployments/releases, paid resources, and consequential external side effects.
7. **Evidence over claims:** A phase is complete only when its acceptance checks have been run and evidence is linked from the PR/report. A checklist or drafted design alone is not completion.
8. **Incremental architecture:** Start with a modular monolith and isolated worker boundary. Add distributed services only when measured requirements justify them.
9. **Traceability:** Each implementation task references relevant requirements, issue, branch/PR, test evidence, and decision records.
10. **No secrets or dataset binaries in Git:** Store secrets in approved secret management and ML artifacts in controlled external storage.

## 2. Phase map

| Phase | Name | Current state | Main exit outcome |
|---|---|---|---|
| 0 | Project initialization | Complete | Repository and working conventions exist |
| 1 | Documentation and specification | Complete | Reviewed product and engineering baseline |
| 2 | Dataset verification | Complete | Fashion-MNIST source and cloud validation evidence |
| 3 | Cloud and AI ecosystem | Complete — owner-approved zero-cost-first decisions and operating model documented | Approved, costed cloud/provider choices |
| 4 | Implementation architecture | Complete — owner-approved design merged through PR #6 | Build-ready technical contracts and designs |
| 5 | Application foundation | In progress — initial backend scaffold on PR #8; database/auth/frontend/deployment remain | Working cloud-hosted application skeleton |
| 6 | Agent orchestration | Not started | Safe, observable, approval-aware agent workflows |
| 7 | Fashion-MNIST ML pipeline | Not started | Reproducible CPU baseline and compact CNN |
| 8 | MLOps and results | Not started | Persisted, comparable experiments and artifacts |
| 9 | Integration and hardening | Not started | Tested, secure, resilient end-to-end product |
| 10 | Portfolio release | Not started | Reviewed public portfolio presentation and reproducibility package |

---

## Phase 0 — Project initialization

**State:** Complete.

### Purpose
Establish the repository as the canonical location for project code, documentation, issues, decisions, and AI collaborator handoffs.

### Completed outcomes
- MLForge GitHub repository created.
- Initial README and project identity established.
- GitHub selected as the shared source of truth.
- Branch/PR-based contribution model documented.

### Evidence
Repository history and the initial project documentation.

### Exit gate
Repository exists, its purpose is clear, and contributors have a documented collaboration path.

## Phase 1 — Documentation and specification

**State:** Complete; baseline merged through PR #1.

### Purpose
Agree on what MLForge should do, its boundaries, architecture, safety controls, and quality expectations before application implementation.

### Completed work packages
- Project brief, target outcomes, scope, exclusions, and constraints.
- SRS with functional and non-functional requirements and first vertical-slice acceptance criteria.
- Logical architecture, workflow lifecycle, ML flow, and control-plane/execution-plane separation.
- Agent responsibilities, typed contracts, tool permissions, and AI collaboration protocol.
- Proposed technology stack, logical data model, and initial API specification.
- Security, privacy, testing, development workflow, deployment, and budget principles.
- Initial roadmap and architecture decision log.

### Exit gate
Owner-reviewed baseline is merged to `main`. Material changes are recorded through reviewed documentation/decision updates.

## Phase 2 — Dataset verification

**State:** Complete; merged through PR #2.

### Purpose
Confirm Fashion-MNIST is actually obtainable in a cloud runtime and that its source, archives, checksums, labels, dimensions, and official split satisfy the project contract.

### Completed work packages
- Selected Fashion-MNIST as the first and only initial benchmark.
- Pinned the upstream Zalando Research source revision and recorded attribution/license notice.
- Recorded the four archive URLs and upstream-published MD5 checksums.
- Implemented a standard-library downloader and gzip/IDX validator.
- Ran the download and validation on a GitHub-hosted Actions runner.
- Verified 60,000 training and 10,000 test examples, 28×28 grayscale images, labels 0–9, and class distributions.
- Recorded a machine-readable registry and cloud verification report.

### Evidence
- [Dataset catalog](datasets/FASHION_MNIST.md)
- [Machine-readable registry](datasets/fashion_mnist.json)
- [Cloud verification report](datasets/VERIFICATION_REPORT.md)
- [Successful verification workflow](https://github.com/adhishmodi/MLForge/actions)

### Exit gate
Four official archives downloaded; all four published checksums matched; all 11 recorded validation assertions passed. Dataset binaries remain outside Git and the official test set remains held out.

---

## Phase 3 — Cloud and AI ecosystem

**State:** Complete — owner-approved direction, ₹0 planned monthly spend, ₹500 hard ceiling, fallback/recovery model, and CI specification documented in [PHASE_3_ECOSYSTEM_RESEARCH.md](PHASE_3_ECOSYSTEM_RESEARCH.md) and [CI_CD.md](CI_CD.md).

### Objective
Select a practical cloud development, application hosting, database, artifact storage, ML execution, and optional runtime-AI setup that can support the first vertical slice without exceeding the ₹500/month target.

### Scope and work packages

#### 3.1 Cloud development and collaboration
- Verify current GitHub Codespaces availability, free quota, storage, compute limits, idle behavior, and supported development workflow.
- Verify Google Colab free-tier constraints relevant to Fashion-MNIST runs: session lifetime, disconnections, resource variability, persistence, and interactive versus unattended use.
- Define which tasks run in Codespaces, GitHub Actions, Colab, or another approved cloud worker.
- Ensure no required task depends on a local IDE or local filesystem.

#### 3.2 Persistent application hosting
- Compare suitable frontend and backend hosting options.
- Record free-tier quotas, sleep/cold-start behavior, build limits, bandwidth, environment variable support, deployment integration, and regional availability.
- Confirm whether the API can remain available independently of Colab sessions.
- Do not treat an interactive notebook as an always-on API server or durable scheduler.

#### 3.3 Database and artifact storage
- Compare managed PostgreSQL or other justified metadata storage options.
- Compare object storage for model weights, plots, reports, and checkpoints.
- Record limits for database size, backups, egress, artifact size, retention, and private access.
- Confirm that metadata and artifacts survive ephemeral worker shutdown.
- Keep raw dataset archives out of Git; use runtime download/cache policy from Phase 2.

#### 3.4 Runtime AI provider strategy
- Decide whether runtime AI is required for the first vertical slice and which agent tasks genuinely need it.
- Define a provider-neutral adapter boundary and typed request/response contract.
- Compare candidate providers/models on capability, price, rate limits, structured output/tool calling, latency, data handling, and availability.
- Keep ChatGPT, Gemini/AI Studio, and DeepSeek Harness as development collaborators; do not make their interactive sessions a runtime dependency.
- Add model/API usage accounting, timeouts, bounded retries, and a disabled-by-default paid path.
- Prefer deterministic tools for dataset work, training, evaluation, and metrics.

#### 3.5 Budget and operational model
- Build a monthly cost worksheet covering hosting, database, storage, egress, compute, and model API usage.
- Record source URLs and the date each price/quota was checked.
- Define hard limits and alert thresholds; if spend cannot be measured or capped, disable that paid path.
- Keep the total paid plan at or below ₹500/month unless the owner explicitly changes the limit.
- Define a no-cost fallback for each critical workflow component where practical.

#### 3.6 CI and repository workflow
- Verify GitHub Actions minutes and artifact retention implications for the intended workflow.
- Define branch protection/review expectations, issue templates, PR template, and required checks.
- Establish CI for formatting, linting, tests, type checks, security checks, and build.
- Avoid running full model training on every PR; use small deterministic smoke tests and manually/scheduled full experiments.

### Deliverables
- Cloud/provider comparison matrix with dated sources.
- Monthly cost estimate and budget-control plan.
- Approved environment topology diagram.
- Runtime AI provider decision record or documented no-provider-yet decision.
- CI/checks and GitHub workflow specification.
- Updated [DEPLOYMENT.md](DEPLOYMENT.md), [TECH_STACK.md](TECH_STACK.md), and [DECISIONS.md](DECISIONS.md) as appropriate.

### Acceptance criteria
- Every required component has a selected option or explicitly documented temporary fallback.
- Pricing and quota evidence is current and linked.
- The estimated monthly paid spend is within ₹500, with paid features disabled until owner approval.
- Cloud-only workflow and ephemeral compute recovery are demonstrated on paper or with a safe free-tier smoke test.
- No production resources or paid services are provisioned without explicit owner approval.

### Dependencies and risks
Depends on Phase 1 architecture and Phase 2 data verification. Main risks are changing free-tier quotas, service sleep limits, storage/egress charges, and over-reliance on interactive notebooks.

### Completion evidence
- [Phase 3 decision record and cost/recovery model](PHASE_3_ECOSYSTEM_RESEARCH.md)
- [CI/CD and GitHub collaboration specification](CI_CD.md)
- [PR template](../.github/PULL_REQUEST_TEMPLATE.md)
- [Bug report form](../.github/ISSUE_TEMPLATE/bug_report.yml)
- [Feature request form](../.github/ISSUE_TEMPLATE/feature_request.yml)
- Owner approval recorded on 2026-11-30.
- External service smoke tests are deferred to Phase 5; no accounts, paid services, or cloud resources were provisioned.

---

## Phase 4 — Implementation architecture design

**State:** Complete — final design baseline merged to `main` through [PR #6](https://github.com/adhishmodi/MLForge/pull/6) on 2026-12-01.

### Objective
Turn the Phase 1 logical architecture and Phase 3 approved topology into build-ready module boundaries, schemas, interfaces, state transitions, and persistence contracts without prematurely implementing application behavior.

### Final deliverables
- [Implementation design](IMPLEMENTATION_DESIGN.md): modular monolith, `src/mlforge` package, `apps/web`, dependency direction, runtime topology, failure and security rules.
- [API contracts](API_CONTRACTS.md): endpoint inventory, Supabase Auth owner scope, payloads, canonical enums, manual worker handoff, errors, pagination, idempotency.
- [Relational schema](PHASE_4_DATABASE_SCHEMA.md): PostgreSQL entities, ownership/FK constraints, indexes, status checks, migration and retention policy.
- [Worker contracts](WORKER_CONTRACTS.md): experiment/run identity, attempt lifecycle, immutable spec, manual Colab handoff, scoped credential, results, failure, cancellation, artifacts.
- [Agent/tool contracts](AGENT_TOOL_CONTRACTS.md): typed envelopes, roles, tool allowlist, permission evaluation, approvals, disabled provider boundary.
- [P0 traceability](PHASE_4_TRACEABILITY.md): SRS requirement → component/contract/data → planned verification.
- [Final decisions](PHASE_4_FINAL_DECISIONS.md): selected design choices and Phase 5 gate.

### Resolved choices
- One backend Python package at `src/mlforge`; frontend in `apps/web`; Pydantic is canonical and OpenAPI generated.
- Supabase Auth JWT validation plus configured single-owner subject allowlist; no open registration or app-managed passwords.
- Manual owner-triggered Colab worker run package; one-attempt 15-minute credential; no durable queue/scheduler.
- Project archive/restore; no physical deletion in first release.
- Metadata/events retained while owner account exists; unpinned artifacts 90 days; pinned artifacts until owner unpins/deletes; redacted operational logs 30 days. Cleanup remains disabled until Phase 8 implementation/tests.
- Canonical IDs and workflow/step/experiment/attempt/approval status enums aligned across API, DB, worker, and traceability docs.

### Cross-document review
API `dataset_slug` resolves to database UUID/revision server-side. `experiments.id` is `experiment_id` and worker `run_id`; each retry creates a new `attempt_id`. Status enums and ownership rules match between API and database constraints. Worker credentials are restricted to one attempt. Agent tools cannot dispatch without server policy/approval. The official test split is locked from training/validation/model selection.

### Acceptance criteria status
- [x] P0 requirements mapped to components/contracts/planned tests.
- [x] API/database/worker identifiers and status enums aligned.
- [x] Valid/invalid payload and security acceptance cases documented.
- [x] Worker interruption, retries, idempotency, and artifact persistence behavior defined.
- [x] Agent least-privilege and no-self-approval boundaries defined.
- [x] Budget, cloud-only, CPU-first, dataset, and provider-disabled constraints preserved.
- [x] Owner confirmed and merged the final decisions and design baseline through PR #6.

### Scope and evidence limits
Phase 4 was documentation/design only. No application tests, database migrations, cloud smoke tests, resource provisioning, secrets, paid services, or deployments were run/created. PR #6 is merged; Phase 5 must implement the contracts and produce executable evidence.

## Phase 5 — Application foundation

**State:** In progress — PR #8 established the cloud development environment and FastAPI scaffold; PR #9 implements the Phase 4 PostgreSQL schema/migrations and Supabase JWT owner-auth foundation. Frontend, project CRUD, browser session handling, and deployment remain.

### Objective
Build the smallest secure, deployable application foundation that supports project creation, authentication, workflow visibility, persistence, and CI, without yet claiming the complete agentic ML workflow.

### Scope and work packages

#### 5.1 Repository and developer experience
- [PR #8] Establish the initial `src/mlforge` backend structure, Python 3.11 Codespaces Dev Container, pinned direct Python dependencies, `.env.example`, `.gitignore`, and editor configuration. A transitive dependency lockfile remains a follow-up; do not describe this direct pinning as a complete lock.
- [PR #8] Document Codespaces setup and backend run/check commands in [PHASE_5_SETUP.md](PHASE_5_SETUP.md).
- [PR #8] Add typed application settings, FastAPI app factory, process liveness/readiness endpoints, request ID middleware, structured JSON logging, and sanitized error responses.
- [PR #8] Add backend unit tests and GitHub Actions formatting, lint, type-check, and test workflow.
- [PR #9] Add SQLAlchemy 2 async persistence, PostgreSQL models for all 14 Phase 4 tables, reversible Alembic initial migration, request-scoped sessions, and PostgreSQL-backed readiness.
- [PR #9] Add fail-closed Supabase JWKS JWT validation (signature, issuer, audience, expiry, subject) and configured single-owner allowlist; tests use ephemeral keys and mocked JWKS.
- Remaining: browser sign-in/session/refresh integration, frontend, project CRUD, broader security/dependency checks, full integration tests, and separately approved preview deployment.

#### 5.2 Backend foundation
- Create application entry point, configuration loading, dependency wiring, and modular routing.
- Add health and readiness endpoints.
- Add structured logs, correlation/request IDs, and consistent error handling.
- Add input validation and API documentation.
- Add database connectivity and migration execution.

#### 5.3 Persistence and authentication
- [PR #9] Implement the Phase 4 database schema and Alembic migrations.
- [PR #9] Implement server-side Supabase JWT verification and the configured owner-subject allowlist.
- [PR #9] Add database readiness, request-scoped async sessions, and schema/foreign-key/auth tests.
- Remaining: frontend login/session transport, refresh behavior, and project-level ownership routes.
- Keep multi-user enterprise features out of the first release unless requirements change.

#### 5.4 Frontend foundation
- Build responsive application shell, navigation, project list/detail, and create-project flow.
- Add loading, empty, error, and unauthorized states.
- Establish accessible forms, keyboard navigation, labels, and mobile layouts.
- Use mock data only where the API is not yet available, and clearly separate mocks from production behavior.

#### 5.5 CI and preview
- Add backend unit tests, frontend tests/build, formatting/lint/type checks, dependency/security checks, and migration checks.
- Connect a preview environment only after Phase 3 cost review.
- Add smoke tests for health, authentication, and project CRUD.
- No public production release without owner approval.

### Deliverables
- Running cloud preview or approved cloud development instance.
- Backend and frontend application skeleton.
- Initial database migrations and owner authentication.
- Health/readiness and structured logging.
- CI quality gates and smoke-test report.
- Updated setup and operations documentation.

### Acceptance criteria
- Owner can sign in and create, view, update, and archive a project.
- Data is persisted across application restarts.
- Unauthorized users cannot access owner resources.
- CI runs on PRs and reports results.
- Secrets are not present in repository history or logs.
- Preview hosting and database usage remain within the approved budget.

### Dependencies and risks
Depends on Phase 3 hosting and Phase 4 contracts. Main risks are free-tier sleeping, environment mismatch, authentication misconfiguration, and overbuilding UI before workflows exist.

---

## Phase 6 — Agent orchestration

**State:** Not started.

### Objective
Introduce inspectable agent-assisted planning and workflow coordination with strict tool permissions, owner approvals, deterministic execution boundaries, and auditable state transitions.

### Scope and work packages

#### 6.1 Workflow engine
- Implement workflow creation, planning, queued/running/approval/succeeded/failed/cancelled states.
- Enforce legal state transitions server-side.
- Persist workflow, step, attempt, and event records.
- Add idempotency keys and safe duplicate-request handling.
- Support bounded retries and explicit retry attempts; never silently overwrite completed runs.

#### 6.2 Initial agent roles
Implement only roles justified by the first vertical slice:
- **Planner:** converts the user objective into a structured plan and ordered tasks.
- **Dataset analyst:** interprets deterministic dataset validation summaries and recommends safe preprocessing.
- **Experiment planner:** proposes model configurations and evaluation plans.
- **Result reviewer:** explains persisted metrics and evidence without modifying measurements.
- **Orchestrator:** routes tasks, validates outputs, and coordinates workflow state; it is not an unrestricted superuser.

#### 6.3 Provider adapter
- Implement the Phase 3 selected provider behind a replaceable adapter.
- Validate structured output against typed schemas.
- Handle timeout, rate limit, malformed response, unavailable provider, and retry exhaustion.
- Record provider/model metadata and usage when available.
- Never log secrets or unnecessary raw dataset contents.

#### 6.4 Tool registry and permissions
- Register deterministic tools for dataset inspection, preprocessing configuration validation, training submission, evaluation, and report generation.
- Define per-tool schemas, role permissions, workflow-state preconditions, timeouts, and output validation.
- Block arbitrary shell, unrestricted filesystem, and arbitrary network execution by agents.
- Treat model output and retrieved content as untrusted data.

#### 6.5 Approval and budget controls
- Add owner approval requests for consequential actions, paid API usage thresholds, public publication, and other configured side effects.
- Ensure agents cannot approve their own proposals.
- Record approver, decision, timestamp, scope, and reason.
- Enforce budget checks before a paid operation, not only after it.

#### 6.6 Observability
- Record agent task, provider, tool, inputs/outputs in appropriately redacted form, duration, retries, and outcome.
- Add workflow timeline and failure diagnostics to the UI.
- Distinguish agent suggestions from deterministic execution results.

### Deliverables
- Workflow state machine and event history.
- Agent contracts and selected provider adapter.
- Tool registry and permission enforcement.
- Approval UI/API and budget guard.
- Agent observability and tests.

### Acceptance criteria
- A user objective produces a schema-valid, reviewable plan.
- An agent cannot call tools outside its permission scope.
- An agent cannot approve its own proposed action.
- Workflow state transitions are validated and persisted.
- Timeouts, malformed output, duplicate requests, and provider failures are handled and visible.
- Paid calls are blocked when disabled or above the approved budget.
- Result summaries cite persisted tool outputs and do not fabricate metrics.

### Dependencies and risks
Requires Phase 4 contracts and Phase 5 authentication/persistence. Main risks are prompt injection, provider variability, hidden API spend, and granting agents excessive authority.

---

## Phase 7 — Fashion-MNIST ML pipeline

**State:** Not started.

### Objective
Build the deterministic, reproducible ML execution path for the verified Fashion-MNIST dataset, including a baseline, compact CNN, held-out evaluation, and artifact persistence.

### Scope and work packages

#### 7.1 Dataset integration
- Load the Phase 2 machine-readable registry.
- Implement on-demand download to ephemeral worker storage using the pinned source revision.
- Reuse integrity and IDX validation logic; fail closed on checksum/schema mismatch.
- Record dataset registry version, source revision, checksum, and validation result per run.
- Never commit data binaries or require Drive uploads.

#### 7.2 Reproducible preprocessing
- Define normalization, tensor shape, dtype, and label mapping.
- Define seeded train/validation split from the official training data only.
- Preserve the official test set untouched for final evaluation.
- Version preprocessing configuration and record it with every run.
- Add deterministic tests for split disjointness, reproducibility, shape, and value range.

#### 7.3 Baseline model
- Implement a simple, CPU-friendly baseline (for example, a documented linear or shallow classical classifier) with fixed input preprocessing.
- Record hyperparameters, random seed, library versions, training duration, and resource usage where available.
- Establish baseline metrics as the comparison reference; do not predeclare an accuracy target without measurement.

#### 7.4 Compact CNN
- Implement a small CNN appropriate for 28×28 grayscale inputs.
- Keep CPU-friendly defaults for batch size, epochs, and model size.
- Add configurable early stopping/checkpointing only where it improves reliability without obscuring reproducibility.
- Make GPU optional and ensure the CPU path is tested.

#### 7.5 Evaluation
- Calculate accuracy, macro precision, macro recall, macro F1, per-class metrics, and confusion matrix using deterministic evaluation code.
- Evaluate selected models on the same held-out official test set.
- Keep validation-based model selection separate from final test evaluation.
- Record evaluation protocol and class ordering.

#### 7.6 Run and artifact integration
- Submit run specs through the worker interface.
- Persist configuration, code revision, seeds, environment versions, logs, metrics, and artifact references.
- Store model weights, plots, and reports in approved artifact storage, not Git.
- Ensure run metadata remains available after ephemeral compute ends.

### Deliverables
- Fashion-MNIST loader/validator integration.
- Versioned preprocessing and seeded split.
- Baseline and compact CNN implementations.
- Evaluation module and metric tests.
- Worker run interface and artifact persistence.
- Experiment report for both models.

### Acceptance criteria
- Data is downloaded and verified automatically in a cloud runtime.
- Train/validation/test separation is tested; no test leakage occurs.
- Baseline and CNN run on CPU with documented resource settings.
- Metrics match independent tests on small known examples.
- Both models use the same evaluation protocol.
- Run records and artifacts remain accessible after worker shutdown.
- The experiment can be reproduced from recorded configuration and code revision within documented tolerance.

### Dependencies and risks
Requires verified Phase 2 dataset, Phase 4 worker contracts, and Phase 5/6 persistence and orchestration. Main risks are runtime disconnects, memory limits, inconsistent random behavior across libraries/hardware, and accidental test leakage.

---

## Phase 8 — MLOps and results

**State:** Not started.

### Objective
Make experiments traceable and comparable, provide a clear results experience, and support model/artifact lifecycle operations without introducing unnecessary paid infrastructure.

### Scope and work packages

#### 8.1 Experiment tracking
- Define immutable run identity and attempt history.
- Persist model name/version, dataset revision, preprocessing, hyperparameters, seed, code SHA, dependency versions, metrics, duration, and artifact references.
- Support filtering and comparison across runs.
- Preserve failed/cancelled attempts for debugging.

#### 8.2 Model and artifact lifecycle
- Define artifact metadata, ownership, checksum, format, size, creation time, and retention.
- Store models, confusion matrices, training curves, evaluation reports, and reproducibility manifests outside Git.
- Add artifact integrity checks and authorized access.
- Define cleanup/retention and export strategy within free-tier storage constraints.
- Model promotion or deletion must be auditable and owner-controlled.

#### 8.3 Results dashboard
- Show run status, model/configuration, dataset provenance, metrics, confusion matrix, per-class metrics, and execution duration.
- Compare selected runs using consistent metrics and clearly disclose differences in configuration.
- Display training curves where available.
- Separate measured results from agent-generated interpretation.
- Support loading, empty, error, and missing-artifact states.

#### 8.4 Reproducibility and reporting
- Generate a report containing source revision, code SHA, environment, configuration, split seed, metrics, and artifact links.
- Provide export in a portable format such as JSON/Markdown.
- Include limitations and do not imply Fashion-MNIST results generalize to real-world deployment.

#### 8.5 Optional model serving
- Evaluate whether a small inference demo materially improves the portfolio.
- Estimate hosting, cold-start, memory, storage, and API costs before implementation.
- Keep serving optional; it must not displace the core reproducible experiment.
- Require owner approval before provisioning any paid or public endpoint.

### Deliverables
- Experiment tracking records and comparison interface.
- Artifact metadata/lifecycle controls.
- Results dashboard and report export.
- Reproducibility manifest.
- Optional serving proposal with cost analysis, if justified.

### Acceptance criteria
- A user can compare at least the baseline and CNN runs.
- Every displayed metric traces to a persisted evaluation result.
- Artifacts are access-controlled and integrity-checked.
- Reports contain sufficient information to reproduce the run.
- Cleanup/retention does not delete required metadata or violate the budget.
- Optional serving is either explicitly deferred or approved after a costed design.

### Dependencies and risks
Requires Phase 7 run outputs and Phase 3 artifact-storage decision. Main risks are storage costs, inconsistent comparison protocols, and presenting AI commentary as measured evidence.

---

## Phase 9 — Integration and hardening

**State:** Not started.

### Objective
Verify the complete user journey and strengthen correctness, security, resilience, accessibility, and cost controls before public portfolio release.

### Scope and work packages

#### 9.1 End-to-end behavior
- Test project creation → objective submission → plan generation → approval where required → dataset validation → training → evaluation → artifact persistence → result review.
- Test workflow cancellation, retry, duplicate requests, and worker restart.
- Verify the user can inspect progress and errors without relying on raw logs.

#### 9.2 Security and privacy
- Test authentication, ownership checks, authorization, and session/token handling.
- Test tool allowlists, agent privilege boundaries, prompt-injection resistance, and approval enforcement.
- Test secret redaction and ensure secrets are absent from logs, artifacts, and repository history.
- Test archive extraction safety, path traversal, decompression limits, and malformed input handling.
- Review dependency vulnerabilities and exposed endpoints.
- Verify no raw dataset content or private information is sent to providers unnecessarily.

#### 9.3 Resilience and recovery
- Simulate worker termination during download, training, and artifact upload.
- Verify incomplete attempts are visible and safely retryable.
- Simulate database/provider/artifact outages and confirm bounded retry behavior.
- Verify idempotent operations do not create duplicate runs or corrupt records.
- Confirm durable metadata survives ephemeral compute loss.

#### 9.4 Performance and cost
- Measure CPU runtime, memory, artifact size, and workflow duration.
- Test rate limits, usage ceilings, budget checks, and paid-provider disabled mode.
- Verify idle services and temporary artifacts can be cleaned up.
- Confirm projected monthly spend remains within ₹500.

#### 9.5 UI and operational readiness
- Review keyboard navigation, labels, contrast, responsive layouts, and error messages.
- Verify health/readiness checks, logs, monitoring, backups/exports, retention, and rollback instructions.
- Review setup, troubleshooting, architecture, and user documentation.

### Deliverables
- End-to-end and security test reports.
- Resilience/recovery evidence.
- Performance and budget report.
- Accessibility review.
- Operational runbook and known-issues list.

### Acceptance criteria
- All critical user journeys pass in the approved cloud environment.
- No known critical/high security issue remains unresolved for the intended release.
- Approval and budget enforcement are tested, not merely documented.
- Worker interruption and retry behavior preserve data integrity.
- CPU-only workflow completes within measured practical limits.
- Monthly paid spend is within the approved cap.
- Owner reviews the release candidate and accepts known limitations.

### Dependencies and risks
Requires integrated Phases 5–8. Do not waive failed security, budget, or data-integrity gates to meet a release date.

---

## Phase 10 — Portfolio release

**State:** Not started.

### Objective
Present MLForge as a credible, reproducible AI/ML engineering portfolio project with clear evidence of architecture, implementation, evaluation, and engineering quality.

### Scope and work packages

#### 10.1 Public project presentation
- Update root README with problem statement, capabilities, architecture diagram, technology choices, setup, and current status.
- Explain the agent control plane versus deterministic ML execution plane.
- Document cloud-only operation, CPU baseline, and cost constraints.
- Add screenshots/GIFs only when they reflect the actual working application.
- Link requirements, architecture, ADRs, tests, and dataset provenance.

#### 10.2 Demonstration
- Prepare a short walkthrough covering project creation, workflow plan, approval, dataset validation, model training, results comparison, and report generation.
- Use a non-sensitive demo account/dataset state.
- Ensure the demo does not expose credentials, private artifacts, or user data.
- If a public hosted demo is not sustainable within the budget, provide screenshots and a reproducible cloud walkthrough instead.

#### 10.3 Reproducibility package
- Publish a sample run configuration and reproducibility manifest.
- Include measured baseline/CNN results with environment and code revision.
- Include test reports and known limitations.
- Explain the held-out test protocol and avoid unsupported performance claims.

#### 10.4 Release controls
- Confirm all required CI gates pass on the release commit.
- Review dependency/security status, secrets, licensing/attribution, and artifact links.
- Confirm cost and retention configuration.
- Obtain explicit owner approval before tagging a release or making a public deployment.
- Record release version, commit SHA, and rollback instructions.

### Deliverables
- Portfolio-quality README and documentation.
- Architecture and workflow visuals.
- Working demo or reproducible demo package.
- Reproducibility and evaluation report.
- Test/security/known-limitations summary.
- Owner-approved release record.

### Acceptance criteria
- A reviewer can understand the problem, architecture, workflow, and measured results from the repository.
- The documented demo path works using cloud tools and does not require local setup.
- Results can be traced to a code revision and run configuration.
- Screenshots and claims represent the actual implementation.
- No secrets or dataset binaries are published.
- License and dataset attribution are clear.
- Owner explicitly approves release/deployment.

### Dependencies and risks
Requires Phase 9 release gates. A polished README cannot substitute for a working, tested, reproducible system.

---

## 3. Cross-phase deliverable and approval matrix

| Area | Required evidence | Approval boundary |
|---|---|---|
| Cloud/provider selection | Dated quota/pricing comparison and cost worksheet | Owner approves provider and any paid plan |
| Architecture | API, schema, module, worker, and agent contracts | Owner reviews build-ready baseline |
| Application | CI, migrations, auth, smoke tests, preview evidence | Owner approves merge and preview credentials |
| Agents | Contract tests, permission tests, audit records | Owner approves consequential tool scopes |
| ML pipeline | Reproducible run configuration, metrics, artifact references | Owner approves benchmark protocol changes |
| MLOps | Run comparison, retention, integrity, report evidence | Owner approves public model/artifact exposure |
| Hardening | E2E, security, resilience, accessibility, budget reports | Owner accepts release candidate |
| Portfolio release | README, demo, reproducibility report, release SHA | Owner approves public release/deployment |

## 4. Definition of done for a phase

A phase may be marked complete only when:
- Its deliverables exist in the repository or approved cloud environment.
- Acceptance criteria have been checked with actual evidence.
- Tests are reported accurately, including failures and exclusions.
- Relevant requirements, architecture, and ADRs are updated.
- Cost, security, privacy, and operational impacts are documented.
- A focused PR is reviewed and merged by the owner.
- The roadmap and changelog are updated to reflect the actual result.

## 5. Current next action

Continue **Phase 5 — Application foundation** from PR #9 after review/merge. Complete the remaining database/migration, Supabase JWT owner authorization, frontend project-management, integration/security checks, and cost-approved preview work packages in focused PRs. Do not provision external services, enable paid usage, publish a deployment, or merge without the required explicit owner approval.

## 6. Related source documents

- [Project brief](PROJECT_BRIEF.md)
- [Software requirements](SRS.md)
- [System architecture](ARCHITECTURE.md)
- [Agent specifications](AGENT_SPECIFICATIONS.md)
- [AI collaboration protocol](AI_COLLABORATION.md)
- [Technology stack](TECH_STACK.md)
- [Database design](DATABASE_DESIGN.md)
- [API specification](API_SPECIFICATION.md)
- [Security requirements](SECURITY.md)
- [Development workflow](DEVELOPMENT_WORKFLOW.md)
- [Testing strategy](TESTING_STRATEGY.md)
- [Deployment and cloud operations](DEPLOYMENT.md)
- [Architecture decision log](DECISIONS.md)
- [Phase checklist](TASKS.md)
