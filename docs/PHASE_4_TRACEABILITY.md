# Phase 4 — P0 Requirement Traceability

**Status:** Initial mapping for owner review; tests are planned, not yet implemented or passed.

| SRS requirement | Owning component | Contract / endpoint / data | Required verification |
|---|---|---|---|
| FR-001 project CRUD/archive | API + project service | Project API; projects | Owner-scope CRUD and archive tests |
| FR-002 objective + dataset | workflow service | WorkflowCreate; datasets | Unknown/disabled dataset rejection |
| FR-003 structured plan | planner + orchestrator | Agent/tool contracts; workflow_steps | Schema and dependency validation |
| FR-004 workflow states | orchestrator | Workflow event contract; workflows | Allowed/forbidden transition tests |
| FR-005 inspect steps/status/logs | API + event store | workflow detail/steps/events | Owner-scoped pagination and ordering |
| FR-007 dataset registry | dataset service | datasets/dataset_revisions | Registry schema/provenance tests |
| FR-008 cloud source download | worker | RunSpec dataset block | Pinned-source download smoke test |
| FR-009 data validation | worker validator | validation report | Phase 2 fixtures and malformed archive tests |
| FR-010 provenance/preprocessing | worker + experiment service | experiments/config/artifacts | Provenance completeness tests |
| FR-012 baseline | ML worker | RunSpec model.family=baseline | CPU baseline smoke test |
| FR-013 compact CNN | ML worker | RunSpec model.family=cnn | CPU CNN smoke test |
| FR-014 training provenance | worker + persistence | experiments/attempts | Seed/config/code/environment persistence |
| FR-015 held-out test | split service | RunSpec split policy | Test leakage prevention tests |
| FR-016 metrics | evaluator | metrics table/result contract | Known-label fixture and finite-value tests |
| FR-017 run comparison | results service | experiment metrics | Same-protocol comparison tests |
| FR-019 typed agent I/O | agent runtime | common envelopes | Valid/invalid schema tests |
| FR-020 tool permissions | tool registry | tool metadata + policy | Role/state/scope denial matrix |
| FR-021 deterministic ownership | worker/evaluator | worker/result contracts | Agents cannot write authoritative metrics |
| FR-022 audit metadata | audit service | agent_invocations/events | Redaction and audit completeness tests |
| FR-023 approval for side effects | approval service | approval lifecycle | Missing/expired/altered-hash denial tests |
| FR-025 persisted run metadata | experiment service | experiments/attempts | Persistence across worker restart |
| FR-026 inspect/compare results | results API | experiment endpoints | Owner-scoped result contract tests |
| FR-027 artifacts outside Git | artifact adapter | artifacts/manifest | Storage/checksum/access tests |
| FR-029 health/readiness/logs | API/observability | /health, /ready | Health and dependency failure tests |
| FR-030 usage accounting | budget service | usage_records | Usage capture and safe estimate tests |
| FR-031 budget enforcement | budget service | tool dispatch guard | Paid path blocked at disabled/limit states |

P0 requirements FR-005/FR-029 observability and FR-023 approval are included even though Phase 6/9 implement deeper behavior. NFRs are cross-cutting: security → API/tool/worker boundaries; reproducibility → RunSpec/experiments; cost → budget guard; reliability → attempts/events/idempotency; privacy → redaction/provider boundary; accessibility → frontend work in Phase 5/9.

No requirement is marked implementation-complete by this design mapping.
