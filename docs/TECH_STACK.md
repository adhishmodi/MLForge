# Technology Stack

**Status:** Phase 3 platform direction and Phase 4 architecture are owner-approved. Phase 5 implementation is in progress; recheck provider terms and quotas before provisioning.

## 1. Selected implementation stack

| Layer | Direction | Notes |
|---|---|---|
| Language | Python 3.11 | Initial backend runtime and direct dependency pins are established in PR #8; transitive lockfile strategy remains open |
| Backend | FastAPI + Pydantic | Pydantic contracts are canonical; OpenAPI generated |
| Backend package | Single `src/mlforge` package | Domain/application/infrastructure/API/worker modules |
| Frontend | React + TypeScript + Vite in `apps/web` | Communicates only through versioned API |
| Styling | Tailwind CSS or accessible lightweight component system | Choose during Phase 5 |
| Database | PostgreSQL via Supabase Free direction | Metadata only; no binary datasets/models |
| ORM/migrations | SQLAlchemy 2 async + Alembic | Implemented in PR #9; PostgreSQL migrations are checked in disposable CI |
| Authentication | Supabase Auth JWT | PR #9 adds JWKS signature/issuer/audience/expiry validation and configured single-owner subject allowlist; no app-managed passwords |
| ML | PyTorch + torchvision | Fashion-MNIST and compact CNN |
| Baseline | scikit-learn | Classical baseline and metrics |
| Artifact storage | Private Cloudflare R2 | Metadata/checksums in PostgreSQL; short-lived authorized access |
| ML execution | Google Colab Free, manually launched | CPU required; GPU optional; never an always-on worker |
| API preview | Render Free | Sleeping preview API; ephemeral local filesystem |
| Frontend hosting | Vercel Hobby | Personal/non-commercial portfolio use only |
| CI/source of truth | GitHub + GitHub Actions | Branch/PR checks and evidence |
| Runtime AI | Disabled initially | Provider-neutral interface only; revisit Phase 6 |

## 2. Architecture constraints

- Begin with a modular monolith; no microservices, Kubernetes, vector DB, or durable queue in the first vertical slice.
- Worker accepts only immutable versioned run specifications; never arbitrary code or shell commands.
- Agents plan/coordinate/interpret; deterministic code validates data, trains models, computes metrics, and persists results.
- ChatGPT, Gemini/AI Studio, and DeepSeek Harness remain development collaborators, not deployed runtime dependencies.
- CPU execution is mandatory. GPU is optional and must never be assumed.
- Cloud-only workflow; no local development requirement or manual Drive upload.

## 3. Budget and operational rules

- Target recurring paid spend: ₹0; hard ceiling: ₹500/month.
- Paid upgrades, billing activation, and unmeasurable usage remain disabled without separate explicit approval.
- Verify current quotas, terms, regions, and pricing before provisioning.
- Supabase free-tier pause/backup constraints and Render sleep/ephemeral storage are accepted for development/demo only; exports and recovery procedures are required.
- R2 artifacts remain private and subject to documented retention.

## 4. Deferred choices

Durable queue/scheduler, multi-user roles, runtime LLM provider, vector database, distributed services, public inference serving, and GPU-specific infrastructure are deferred until a measured need and reviewed ADR exist. See [Phase 4 final decisions](PHASE_4_FINAL_DECISIONS.md).
