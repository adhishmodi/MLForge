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


## ADR-009 — Zero-cost-first cloud ecosystem

- **Status:** Accepted by project owner on 2026-11-30; provisioning deferred
- **Decision:** Use GitHub Codespaces and Actions, Google Colab Free, Vercel Hobby for personal non-commercial frontend hosting, Render Free for sleeping API preview, Supabase Free PostgreSQL for development/demo metadata, and Cloudflare R2 Standard for artifacts within free allowances.
- **Reason:** Satisfy cloud-only workflow and portfolio goals while targeting ₹0 planned recurring spend under a ₹500/month hard ceiling.
- **Consequences:** Accept sleep/pause/ephemeral limitations; keep database exports and artifact manifests; CPU is mandatory and GPU optional; external service smoke tests occur in Phase 5. Recheck quotas and terms before provisioning. No paid upgrade or billing activation is authorized.

## ADR-010 — Defer runtime AI provider

- **Status:** Accepted by project owner on 2026-11-30
- **Decision:** Do not enable a deployed runtime LLM for the initial application foundation. Keep a provider-neutral typed adapter boundary and revisit in Phase 6 only if a concrete agent task requires it.
- **Reason:** Deterministic ML work does not require an LLM; avoid API cost and unnecessary external dependency.
- **Consequences:** ChatGPT, Gemini/AI Studio, and DeepSeek Harness remain development collaborators. API keys and runtime model calls are not required in Phase 5.

## ADR-011 — Cloud-only recovery and cost guardrails

- **Status:** Accepted by project owner on 2026-11-30
- **Decision:** ₹500/month is a hard paid-spend ceiling; ₹0 is the planned operating cost. Paid overages, GPU compute, and service upgrades are disabled unless separately approved. Colab workers must be restartable and external state/artifacts must be recoverable.
- **Reason:** Preserve affordability and reproducibility under ephemeral cloud runtimes.
- **Consequences:** Use bounded retries, deterministic seeds/configuration, artifact checksums/manifests, database exports, and a no-cost fallback matrix. See [Phase 3 decision record](PHASE_3_ECOSYSTEM_RESEARCH.md).

## ADR-012 — Single backend package and generated contracts

- **Status:** Proposed for Phase 4 owner confirmation
- **Decision:** Use one backend package rooted at `src/mlforge`, keep the frontend in `apps/web`, and treat Pydantic boundary/domain models as canonical with generated OpenAPI/JSON Schema.
- **Reason:** Avoid duplicated schemas and reduce packaging complexity.
- **Consequences:** No separate `packages/python` source copy; contract fixtures must validate generated OpenAPI.

## ADR-013 — Supabase Auth and single-owner authorization

- **Status:** Proposed for Phase 4 owner confirmation
- **Decision:** Validate Supabase Auth JWTs (JWKS, issuer, audience, expiry, subject) and authorize only the configured `MLFORGE_OWNER_SUBJECT` for the initial single-owner release.
- **Reason:** Align identity with the Phase 3 Supabase direction without storing passwords or enabling public registration.
- **Consequences:** Recheck current provider behavior/quotas before Phase 5 provisioning; never expose service-role credentials to the browser.

## ADR-014 — Manual Colab worker handoff

- **Status:** Proposed for Phase 4 owner confirmation
- **Decision:** Use owner-triggered run-package creation and a 15-minute, single-attempt worker credential; the owner launches the pinned CPU-first worker in Colab. No durable queue or scheduler in the first vertical slice.
- **Reason:** Colab Free is ephemeral and cannot be treated as an always-on service.
- **Consequences:** Worker interruption is recorded; retry creates a new attempt. Credentials are hashed at rest and scoped to one attempt.

## ADR-015 — Project archive and retention defaults

- **Status:** Proposed for Phase 4 owner confirmation
- **Decision:** Archive/restore projects; keep metadata and audit events while the owner account exists; retain unpinned artifacts for 90 days, owner-pinned artifacts until explicitly unpinned/deleted, and redacted operational logs for 30 days. No automatic cleanup until Phase 8 tests exist.
- **Reason:** Preserve provenance while bounding object storage and log retention.
- **Consequences:** Physical account/project deletion is deferred; retention cleanup must preserve artifacts referenced by pinned reproducibility reports.

## ADR-016 — Canonical run identity and status enums

- **Status:** Proposed for Phase 4 owner confirmation
- **Decision:** `experiments.id` is both `experiment_id` and worker `run_id`; each retry creates a new `attempt_id`. Canonical workflow/step/experiment/attempt/approval enums are defined in `API_CONTRACTS.md` and mirrored by DB constraints.
- **Reason:** Remove identifier and lifecycle ambiguity across API, database, and worker contracts.
- **Consequences:** Phase 5 schema and contract tests must enforce the exact enums and identity mapping.
