# Project Roadmap and Tasks

**Status:** Phase 1 documentation baseline merged; Phase 2 dataset verification complete.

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
- [x] Test direct download from a cloud runtime and retain execution evidence (GitHub Actions run #3).
- [x] Verify sample counts, image dimensions, labels, and split integrity using downloaded files.
- [x] Record dataset provenance and completed validation report.
- [x] Finalize dataset registry entry.

**Phase 2 evidence:** [Cloud verification report](datasets/VERIFICATION_REPORT.md) · [GitHub Actions run #3](https://github.com/adhishmodi/MLForge/actions/runs/46467072582).

## Phase 3 — Cloud and AI ecosystem
- [ ] Verify current Codespaces and Colab quotas/constraints.
- [ ] Compare backend, database, and artifact hosting options against ₹500/month.
- [ ] Decide provider-neutral runtime AI adapter and initial provider(s).
- [ ] Define GitHub issue/branch/PR conventions and CI.
- [ ] Create development, preview, and demo environments without exceeding approved budget.

## Phase 4 — Architecture implementation design
- [ ] Convert logical architecture into component/module design.
- [ ] Finalize API schemas and OpenAPI contract.
- [ ] Finalize database ERD and migrations.
- [ ] Define worker execution and persistence interfaces.
- [ ] Define agent/tool schemas and approval state machine.

## Phase 5 — Application foundation
- [ ] Backend skeleton, configuration, health checks, and logging.
- [ ] Frontend shell and navigation.
- [ ] Database connection and first migrations.
- [ ] Authentication and authorization.
- [ ] CI quality gates.

## Phase 6 — Agent orchestration
- [ ] Workflow state machine and event history.
- [ ] Typed agent contracts and provider adapters.
- [ ] Tool registry and permission enforcement.
- [ ] Approval gates, retries, and budget enforcement.
- [ ] Agent observability.

## Phase 7 — Fashion-MNIST ML pipeline
- [ ] Dataset registry and downloader.
- [ ] Integrity and schema validator.
- [ ] Reproducible preprocessing and data splits.
- [ ] Baseline classifier.
- [ ] Compact CPU-capable CNN.
- [ ] Evaluation metrics and confusion matrix.
- [ ] Experiment metadata and artifact persistence.

## Phase 8 — MLOps and results
- [ ] Run comparison and result dashboard.
- [ ] Model/artifact versioning.
- [ ] Reproducibility report.
- [ ] Deployment packaging and health checks.
- [ ] Optional model-serving demo, subject to cost review.

## Phase 9 — Integration and hardening
- [ ] End-to-end workflow tests.
- [ ] Security and permission tests.
- [ ] Resilience and restart tests.
- [ ] Cost/budget tests.
- [ ] Accessibility and UI review.
- [ ] Documentation and operational review.

## Phase 10 — Portfolio release
- [ ] Public README with architecture and demo.
- [ ] Screenshots and short walkthrough.
- [ ] Reproducible benchmark report.
- [ ] Known limitations and future roadmap.
- [ ] Owner-approved release/deployment.

## Milestone rule

Do not start a later phase merely because earlier tasks were drafted. Complete its acceptance criteria and obtain owner review where a decision or approval is required.
