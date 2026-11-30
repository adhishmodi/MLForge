# Project Roadmap and Tasks

**Status:** Phases 1–3 complete; Phase 4 is next. See [Phase 3 decision record](PHASE_3_ECOSYSTEM_RESEARCH.md) and [CI/CD specification](CI_CD.md).

The detailed scope, deliverables, dependencies, and acceptance gates for every phase are maintained in [DETAILED_PHASES.md](DETAILED_PHASES.md). This file is the concise execution checklist; do not treat a checkbox as complete without evidence.

## Phase 0 — Project initialization
- [x] Create GitHub repository.
- [x] Establish initial README.
- [x] Review and approve Phase 1 documentation.
- [x] Merge documentation baseline after owner approval.

## Phase 1 — Documentation and specification
- [x] Project brief.
- [x] Software requirements specification.
- [x] Logical architecture.
- [x] Agent specifications.
- [x] AI collaboration protocol.
- [x] Proposed technology stack.
- [x] Logical database design.
- [x] Initial API specification.
- [x] Security and safety requirements.
- [x] Development workflow.
- [x] Testing strategy.
- [x] Deployment and budget strategy.
- [x] Roadmap and decision log.
- [x] Owner review and approval; PR #1 merged to main.

## Phase 2 — Dataset verification
- [x] Select Fashion-MNIST as the initial benchmark.
- [x] Verify upstream source, published license notice/attribution, pinned retrieval revision, and published MD5 checksums.
- [x] Test direct download from a cloud runtime and retain execution evidence.
- [x] Verify sample counts, image dimensions, labels, and split integrity using downloaded files.
- [x] Record dataset provenance and completed validation report.
- [x] Finalize dataset registry entry.

**Phase 2 evidence:** [Cloud verification report](datasets/VERIFICATION_REPORT.md) · [GitHub Actions](https://github.com/adhishmodi/MLForge/actions).

## Phase 3 — Cloud and AI ecosystem

**Status:** Complete — owner-approved zero-cost-first topology, ₹0 planned spend, ₹500 hard ceiling, fallback/recovery plan, and CI specification recorded. External service smoke tests are deferred to Phase 5.
- [x] Verify current Codespaces and Colab quotas, limits, and runtime constraints (official sources; see [Phase 3 research](PHASE_3_ECOSYSTEM_RESEARCH.md)).
- [x] Compare frontend/backend hosting options and persistent API availability (Vercel, Render, Cloudflare Pages candidates; see research).
- [x] Compare database and object/artifact storage options, including retention and egress (Supabase and R2 candidates; see research).
- [x] Compare optional runtime AI providers and define provider-neutral adapter direction; runtime AI remains disabled pending approval.
- [x] Build dated monthly cost worksheet covering hosting, DB, storage, compute, egress, and model APIs (₹0 planned; ₹500 hard ceiling).
- [x] Define no-cost fallback paths and disable unmeasurable paid paths.
- [x] Define CI checks, branch protection/review expectations, and PR/issue templates (settings state remains unverified; enable when stable checks exist).
- [x] Obtain owner approval for zero-cost-first provider direction; all paid usage remains separately gated.

**Phase 3 evidence:** [Decision record](PHASE_3_ECOSYSTEM_RESEARCH.md) · [CI/CD specification](CI_CD.md) · [PR template](../.github/PULL_REQUEST_TEMPLATE.md) · [Bug form](../.github/ISSUE_TEMPLATE/bug_report.yml) · [Feature form](../.github/ISSUE_TEMPLATE/feature_request.yml).

## Phase 4 — Implementation architecture design
- [ ] Define repository/module boundaries and dependency direction.
- [ ] Finalize API request/response schemas and OpenAPI contract.
- [ ] Finalize database ERD, indexes, constraints, and migration/rollback plan.
- [ ] Define versioned run specification and worker submission/status/result contracts.
- [ ] Define artifact metadata and storage interfaces.
- [ ] Define typed agent/tool schemas, scopes, timeouts, and validation.
- [ ] Define workflow/approval state machine and idempotency/retry behavior.
- [ ] Map P0 requirements to components, contracts, and tests; owner review.

## Phase 5 — Application foundation
- [ ] Establish cloud-friendly project structure, dependency management, and environment templates.
- [ ] Implement backend configuration, health/readiness, structured logs, and error handling.
- [ ] Implement database connectivity and initial migrations.
- [ ] Implement owner authentication, sessions, and server-side authorization.
- [ ] Implement responsive frontend shell and project CRUD.
- [ ] Add CI formatting, lint, type/static checks, tests, build, and dependency/security checks.
- [ ] Deploy a cost-approved preview and run smoke tests.

## Phase 6 — Agent orchestration
- [ ] Implement workflow states, transitions, event history, and attempt tracking.
- [ ] Implement Planner, Dataset Analyst, Experiment Planner, and Result Reviewer contracts.
- [ ] Implement replaceable runtime provider adapter and structured-output validation.
- [ ] Implement allowlisted deterministic tool registry and role/workflow permission checks.
- [ ] Implement approval request/decision flow and enforce no self-approval.
- [ ] Implement bounded retries, timeouts, idempotency, and budget checks.
- [ ] Add redacted agent/tool observability and permission/failure tests.

## Phase 7 — Fashion-MNIST ML pipeline
- [ ] Integrate Phase 2 dataset registry and on-demand cloud downloader.
- [ ] Implement integrity/schema validation in the worker path.
- [ ] Implement versioned preprocessing and seeded train/validation split from training data only.
- [ ] Preserve official test set for final evaluation only.
- [ ] Implement and measure a CPU-friendly baseline classifier.
- [ ] Implement compact CPU-capable CNN; GPU remains optional.
- [ ] Implement accuracy, macro precision/recall/F1, per-class metrics, and confusion matrix.
- [ ] Persist run configuration, code/environment provenance, metrics, logs, and artifact references.
- [ ] Produce reproducibility report and compare baseline/CNN using the same protocol.

## Phase 8 — MLOps and results
- [ ] Implement immutable experiment/run identity and attempt history.
- [ ] Implement artifact metadata, integrity checks, access controls, and retention/cleanup.
- [ ] Build results dashboard with run details and comparable metrics.
- [ ] Build model/run comparison and separate measured metrics from AI commentary.
- [ ] Generate portable reproducibility reports/manifests.
- [ ] Evaluate optional inference demo with cost analysis; defer if not justified.
- [ ] Verify artifacts and metadata remain available after worker shutdown.

## Phase 9 — Integration and hardening
- [ ] Run full project-to-result end-to-end workflow tests.
- [ ] Test auth, ownership, agent permissions, prompt-injection boundaries, and approval gates.
- [ ] Test malformed archives, path traversal, resource limits, and secret redaction.
- [ ] Test worker interruption, retries, provider/storage outages, and idempotency.
- [ ] Measure CPU runtime, memory, artifact size, and monthly cost.
- [ ] Review accessibility, responsive behavior, and UI error states.
- [ ] Complete security/dependency review, operations runbook, backup/export, retention, and rollback checks.
- [ ] Obtain owner acceptance of release candidate.

## Phase 10 — Portfolio release
- [ ] Publish accurate README, architecture visuals, setup, and workflow documentation.
- [ ] Prepare working demo or reproducible cloud demo package.
- [ ] Publish measured baseline/CNN benchmark and reproducibility manifest.
- [ ] Add screenshots/walkthrough and known limitations.
- [ ] Review license, dataset attribution, secrets, security, and artifact exposure.
- [ ] Verify CI and release commit; obtain owner approval before release/deployment.

## Milestone rule

Do not start a later phase merely because earlier tasks were drafted. Complete its acceptance criteria and obtain owner review where a decision or approval is required. See [DETAILED_PHASES.md](DETAILED_PHASES.md) for full phase plans.
