# MLForge Documentation

This directory is the project’s documentation source of truth. Requirements and design decisions here govern implementation until superseded through a reviewed change.

## Document index

| Document | Purpose |
|---|---|
| [PROJECT_BRIEF.md](PROJECT_BRIEF.md) | Vision, outcomes, scope, constraints, and success measures |
| [SRS.md](SRS.md) | Functional and non-functional requirements |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System boundaries, components, and runtime flows |
| [AGENT_SPECIFICATIONS.md](AGENT_SPECIFICATIONS.md) | Agent roles, tools, inputs, outputs, and safety boundaries |
| [AI_COLLABORATION.md](AI_COLLABORATION.md) | ChatGPT, Gemini, DeepSeek, and GitHub collaboration protocol |
| [TECH_STACK.md](TECH_STACK.md) | Technology choices and rationale |
| [DATABASE_DESIGN.md](DATABASE_DESIGN.md) | Logical entities and persistence strategy |
| [API_SPECIFICATION.md](API_SPECIFICATION.md) | Initial API contract |
| [SECURITY.md](SECURITY.md) | Threat model and security controls |
| [DEVELOPMENT_WORKFLOW.md](DEVELOPMENT_WORKFLOW.md) | Branching, issues, reviews, and contribution rules |
| [TESTING_STRATEGY.md](TESTING_STRATEGY.md) | Verification levels and acceptance gates |
| [DEPLOYMENT.md](DEPLOYMENT.md) | Cloud deployment and cost controls |
| [datasets/README.md](datasets/README.md) | Dataset registry index and provenance records |
| [datasets/FASHION_MNIST.md](datasets/FASHION_MNIST.md) | Fashion-MNIST source, license notice, retrieval, and validation contract |
| [datasets/VERIFICATION_REPORT.md](datasets/VERIFICATION_REPORT.md) | Actual cloud download and validation evidence |
| [DETAILED_PHASES.md](DETAILED_PHASES.md) | Full objectives, work packages, deliverables, dependencies, and acceptance gates for Phases 0–10 |
| [PHASE_5_SETUP.md](PHASE_5_SETUP.md) | Cloud-only Codespaces setup and backend development commands for Phase 5 |
| [PHASE_5_DATABASE_AUTH.md](PHASE_5_DATABASE_AUTH.md) | PostgreSQL schema/migrations, database configuration, and Supabase JWT owner-auth setup |
| [PHASE_3_ECOSYSTEM_RESEARCH.md](PHASE_3_ECOSYSTEM_RESEARCH.md) | Owner-approved cloud topology, dated quotas, cost model, fallbacks, and Phase 3 acceptance evidence |
| [IMPLEMENTATION_DESIGN.md](IMPLEMENTATION_DESIGN.md) | Phase 4 component boundaries, dependency direction, runtime and failure design |
| [API_CONTRACTS.md](API_CONTRACTS.md) | Finalized Phase 4 endpoint and request/response contracts |
| [PHASE_4_DATABASE_SCHEMA.md](PHASE_4_DATABASE_SCHEMA.md) | Phase 4 relational schema, ERD, indexes, constraints, and migration policy |
| [WORKER_CONTRACTS.md](WORKER_CONTRACTS.md) | Versioned ML run, dispatch, status, result, failure, and artifact contracts |
| [AGENT_TOOL_CONTRACTS.md](AGENT_TOOL_CONTRACTS.md) | Agent envelopes, allowlisted tools, permission and approval rules |
| [PHASE_4_TRACEABILITY.md](PHASE_4_TRACEABILITY.md) | P0 SRS-to-component/contract/test traceability map |\n| [PHASE_4_FINAL_DECISIONS.md](PHASE_4_FINAL_DECISIONS.md) | Finalized Phase 4 architecture choices and Phase 5 gate |
| [CI_CD.md](CI_CD.md) | Branch/review policy, CI stages, workflow security, artifact retention, and GitHub collaboration specification |
| [TASKS.md](TASKS.md) | Concise phased implementation checklist |
| [DECISIONS.md](DECISIONS.md) | Architecture decision log |
| [CHANGELOG.md](CHANGELOG.md) | Project change history |

## Status
- Phase 1 documentation baseline: merged to `main` via PR #1.
- Selected initial benchmark: Fashion-MNIST.
- Phase 2 dataset verification: complete; all four archives downloaded and all 11 validation assertions passed in GitHub Actions.
- Phase 3: decision gate complete; external free-tier integration smoke tests are scheduled for Phase 5 after the app skeleton exists.
- Phase 4: complete; final design contracts and decisions were owner-approved and merged through PR #6 on 2026-12-01.
- Phase 5 application foundation: next; implementation has not started.

## Change policy
Update the relevant specification and decision record in the same pull request as any material design change. Do not silently contradict existing requirements.
