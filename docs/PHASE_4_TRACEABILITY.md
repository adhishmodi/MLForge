# Phase 4 — P0 Requirement Traceability

**Status:** Design mapping finalized; verification tests are planned for later implementation phases and have not yet passed.

| SRS requirement | Owning component | Canonical contract/data | Planned verification |
|---|---|---|---|
| FR-001 project CRUD/archive | Project API/service | projects; archive/restore endpoints | Owner-scope CRUD, reversible archive |
| FR-002 objective + dataset | Workflow service | WorkflowCreate.dataset_slug; datasets/revisions | Unknown/disabled slug rejection |
| FR-003 structured plan | Planner/orchestrator | Agent envelopes; workflow_steps | Schema/dependency validation |
| FR-004 workflow states | Orchestrator | Workflow status enum + events | Allowed/forbidden transition matrix |
| FR-005 inspect steps/status/logs | API/event store | steps/events cursor API | Owner scope, stable sequence/pagination |
| FR-007 dataset registry | Dataset service | datasets/dataset_revisions | Registry provenance/schema validation |
| FR-008 cloud source download | Worker | RunSpec dataset block | Pinned source/checksum smoke test |
| FR-009 data validation | Worker validator | Validation report | Phase 2 fixtures/malformed archive tests |
| FR-010 provenance/preprocessing | Worker/experiment service | experiments/run spec/artifacts | Complete provenance assertion |
| FR-012 baseline | ML worker | model.family=baseline | CPU baseline smoke test |
| FR-013 compact CNN | ML worker | model.family=cnn | CPU CNN smoke test |
| FR-014 training provenance | Worker/persistence | experiments/attempts | Seed/config/code/environment persistence |
| FR-015 held-out test | Split service | official_test_locked | Leakage rejection tests |
| FR-016 metrics | Evaluator | metrics/result manifest | Known-label and finite-value tests |
| FR-017 run comparison | Results service | Experiment metrics API | Same-protocol comparison |
| FR-019 typed agent I/O | Agent runtime | Agent envelopes v1.0 | Valid/invalid schema tests |
| FR-020 tool permissions | Tool registry/policy | Tool metadata + role/state/scope | Denial matrix |
| FR-021 deterministic ownership | Worker/evaluator | Run/result contract | Agent cannot write authoritative metrics |
| FR-022 audit metadata | Audit service | agent_invocations/events | Redaction and audit completeness |
| FR-023 approval for side effects | Approval service | Approval lifecycle + action hash | Missing/expired/altered-hash denial |
| FR-025 persisted run metadata | Experiment service | experiment_id/run_id + attempts | Persistence across worker restart |
| FR-026 inspect/compare results | Results API | experiment endpoints | Owner-scoped result tests |
| FR-027 artifacts outside Git | Artifact adapter | private R2 object key + manifest | Checksum/access/retention tests |
| FR-029 health/readiness/logs | API/observability | /health, /ready | Dependency failure/readiness tests |
| FR-030 usage accounting | Budget service | usage_records | Usage capture and estimate tests |
| FR-031 budget enforcement | Budget service | pre-dispatch guard | Paid path blocked while disabled/over limit |

## Cross-cutting rules

- Ownership: all project-scoped rows resolve through projects.owner_id and authenticated Supabase subject.
- Statuses: canonical enums are defined in API_CONTRACTS.md and mirrored by database CHECK constraints.
- Identity: experiment.id is run_id; experiment_attempts.id is attempt_id.
- Reliability: idempotency, attempt history, manual worker interruption, and artifact checksum verification are contract requirements.
- Security: Supabase JWT + configured owner subject; one-attempt worker credentials; private artifact storage; no unrestricted agent tools.
- Budget: ₹0 planned recurring spend, ₹500/month hard ceiling; runtime AI and paid paths disabled by default.
- Accessibility: frontend requirements are implemented/tested in Phases 5 and 9.

No requirement is marked implementation-complete by this design mapping. Phase 5–9 must add tests and link actual evidence.
