# Phase 3 — Cloud and AI ecosystem decision record

**Status:** Owner-approved zero-cost-first direction; implementation and account provisioning deferred to Phase 5  
**Decision date:** 2026-11-30  
**Budget ceiling:** ₹500/month maximum paid spend; target ₹0 recurring spend  
**Benchmark:** Fashion-MNIST only

This records the selected direction and operational controls. Free-tier availability and terms can change; recheck provider dashboards and official pricing before provisioning. Approval of this plan is not authorization to enable paid billing or exceed free quotas.

## 1. Approved environment topology

| Concern | Selected direction | Use and constraints |
|---|---|---|
| Source of truth | GitHub | Issues, branches, PRs, docs, code, evidence |
| Cloud development | GitHub Codespaces Free allowance | Browser-based editing/tests; 2-core machine, stop when idle |
| CI / cloud smoke tests | GitHub Actions standard hosted runners | PR checks and deterministic smoke tests; public-repository standard runner use is free |
| Interactive ML execution | Google Colab Free | Optional, on-demand CPU-first training; GPU availability not guaranteed; not persistent |
| Frontend | Vercel Hobby | Static frontend for personal, non-commercial portfolio use only; reassess if use becomes commercial |
| API preview | Render Free Web Service | Temporary FastAPI preview; sleeps after 15 minutes idle, cold starts, ephemeral filesystem |
| Metadata database | Supabase Free PostgreSQL | Development/demo metadata; 500 MB DB, 5 GB egress, pauses after 7 days low activity; no automatic backups |
| Artifact storage | Cloudflare R2 Standard | Private artifacts within 10 GB-month, 1M Class A and 10M Class B monthly free allowances |
| Runtime AI | No provider initially | Provider-neutral adapter only; evaluate in Phase 6 if a real agent task needs it |
| Dataset | Fashion-MNIST pinned upstream source | Download at runtime; no dataset archives in Git or manual Drive upload |

**Topology:** GitHub is the source of truth and Actions CI. Codespaces is the cloud IDE. Vercel static frontend → Render preview API → Supabase metadata. API/worker stores durable artifacts in private R2. Colab is manually launched, restartable ML execution. Runtime AI remains disabled.

This is a portfolio/development topology, not an always-on production SLA.

```mermaid
flowchart TD
  OWNER[Owner and AI collaborators] --> GH[GitHub source of truth]
  GH --> CI[GitHub Actions CI]
  OWNER --> CS[Codespaces cloud IDE]
  UI[Vercel Hobby static frontend] --> API[Render Free API preview]
  API --> DB[(Supabase Free PostgreSQL)]
  API --> R2[(Cloudflare R2 Standard artifacts)]
  COLAB[Colab Free CPU-first runtime] --> DATA[Fashion-MNIST pinned upstream]
  COLAB --> R2
  API -. optional; disabled initially .-> LLM[Runtime AI adapter]
```

## 2. Dated quota and pricing evidence

Checked 2026-11-30 against official provider documentation:

| Provider | Relevant allowance / behavior | Decision impact |
|---|---|---|
| GitHub Codespaces | Personal Free: 120 core-hours and 15 GB-month storage; use is restricted after allowance if no paid spending is enabled | A 2-core machine uses 2 core-hours/hour; up to 60 active hours if compute is the limiting quota |
| GitHub Actions | Standard hosted runners free for public repositories; private usage/storage depends on plan | Keep repo public and artifacts short-lived |
| Google Colab Free | Dynamic resource limits; sessions can run up to 12 hours depending on availability and usage; GPU not guaranteed | CPU path required; checkpoint and restart |
| Vercel Hobby | $0; personal, non-commercial use; usage caps apply | Use only while project remains personal/non-commercial |
| Render Free | Sleeps after 15 minutes idle; wake-up about one minute; ephemeral filesystem; free Postgres expires after 30 days | API preview only; never use free Render Postgres for durable data |
| Supabase Free | $0; 500 MB DB, 5 GB egress, 1 GB file storage, 2 active projects; pause after 1 week inactivity | Metadata only; export regularly; resume when paused |
| Cloudflare R2 Standard | 10 GB-month, 1M Class A and 10M Class B free monthly operations; $0.015/GB-month beyond included storage; internet egress free | Monitor usage; disable paid overages |

Official sources:
- GitHub Codespaces allowance: https://docs.github.com/en/billing/reference/product-usage-included
- GitHub Actions billing: https://docs.github.com/en/actions/concepts/billing-and-usage
- Colab FAQ: https://research.google.com/colaboratory/faq.html
- Vercel Hobby and pricing: https://vercel.com/docs/plans/hobby ; https://vercel.com/pricing
- Render Free: https://render.com/docs/free
- Supabase pricing, pausing, backups: https://supabase.com/pricing ; https://supabase.com/docs/guides/platform/free-project-pausing ; https://supabase.com/docs/guides/platform/backups
- R2 pricing: https://developers.cloudflare.com/r2/pricing/

## 3. Monthly cost worksheet

Expected first-iteration spend is ₹0/month if usage stays inside free allowances and no paid features are activated.

| Cost component | Planned monthly use | Planned charge | Guardrail |
|---|---|---:|---|
| GitHub + public Actions | PR CI, short smoke tests, 7-day artifacts | ₹0 | Public standard runners only; no larger runners |
| Codespaces | 2-core sessions within personal allowance | ₹0 | Stop idle; no paid overage |
| Colab | Occasional CPU-first sessions | ₹0 | No paid compute units; GPU optional |
| Vercel Hobby | Personal static frontend within quota | ₹0 | No commercial use; no paid plan |
| Render Free | One sleeping API preview | ₹0 | Accept cold starts; no upgrade |
| Supabase Free | One metadata database within quota | ₹0 | Export; accept pause; no upgrade |
| Cloudflare R2 Standard | Artifacts within free storage/operation allowances | ₹0 | Monitor usage; no paid overages |
| Runtime AI APIs | Disabled | ₹0 | No API key or model calls |
| **Total planned** | **Free-tier-only operation** | **₹0/month** | **₹500/month hard ceiling; no automatic paid fallback** |

Assumptions: public GitHub repository; standard Actions runners; limited Codespaces use; no Colab paid units; Vercel remains personal/non-commercial; one Render Free preview; one Supabase Free project; R2 stays within allowances; no runtime AI calls. This is a quota-based estimate, not a guarantee under arbitrary usage. If a provider changes its free tier or requires paid activation, pause that component and request owner review.

### Hard budget policy

- ₹500/month is the hard ceiling; ₹0 is the operating target.
- No service may silently upgrade, enable paid overages, or fall back to paid compute.
- Before any paid feature is considered, calculate INR cost using then-current exchange rate and applicable tax, record source/date, and obtain fresh explicit approval.
- Thresholds: 50% review; 80% freeze optional usage; 100% block optional paid usage.
- Runtime AI, paid GPU, paid hosting, and paid database tiers remain disabled.
- If usage cannot be measured or bounded, disable the paid path.

## 4. Runtime AI decision

**Decision: no runtime AI provider for the initial application foundation.**

ChatGPT, Gemini/AI Studio, and DeepSeek Harness remain development collaborators only. Their subscriptions or interactive sessions do not provide deployed application API credentials or credits.

- Keep a provider-neutral interface and typed request/response schema for later.
- In Phase 6, evaluate one API provider only if a concrete agent task requires it.
- Benchmark with synthetic/non-sensitive prompts; record model, latency, token counts, estimated INR cost, failures, and retries.
- Feature flag defaults to off; use strict per-run and monthly caps.
- Never send secrets or raw Fashion-MNIST data to an LLM.
- Deterministic code owns validation, preprocessing, training, evaluation, metrics, and artifact persistence.

## 5. No-cost fallback and recovery matrix

| Component | Failure / limit | No-cost fallback and recovery |
|---|---|---|
| Codespaces | Quota exhausted/session lost | Use GitHub web editing for docs; wait for quota reset; restore from Git; do not switch to paid machine |
| GitHub Actions | Runner unavailable/limit reached | Retry later; run deterministic checks in Codespaces; keep full training out of PR CI |
| Colab | Runtime disconnect/GPU unavailable | Restart on CPU; re-download pinned dataset; use deterministic seeds and checkpoints in R2; rerun if storage unavailable |
| Vercel Hobby | Usage cap or plan eligibility issue | Keep frontend build reproducible; evaluate Cloudflare Pages as separately reviewed static-host fallback; no automatic upgrade |
| Render Free API | Sleeps/cold start/unavailable | Bounded retry; show service unavailable; use Codespaces API for development; never rely on process memory |
| Supabase Free | Paused/unavailable/quota exceeded | Resume; restore metadata from logical export; schema migrations remain in Git; no paid DB fallback |
| R2 | Limit/outage | Preserve artifact manifest/checksum; regenerate derived artifacts from run config; retry upload; never commit binaries to Git |
| Runtime AI | Outage/rate limit/budget reached | Disable AI commentary/planning and use deterministic workflow/manual plan |
| Cloud provider outage | Service unavailable | GitHub remains source of truth; preserve task state/configs in Git/exports; resume after recovery |

### Recovery invariants

1. Every ML run is reconstructable from dataset registry version, code revision, config, seed, and environment manifest.
2. Worker memory and local filesystem are disposable; persisted metadata/artifacts or a reproducible rerun are authoritative.
3. Every artifact has a checksum and metadata manifest; uploads are idempotent by run/artifact identity.
4. Database schema changes are versioned migrations; export before risky changes.
5. No credentials, dataset archives, checkpoints, or model weights are committed to Git.
6. Optional service failure must not prevent deterministic ML work from running manually in a cloud notebook.

## 6. CI, branches, templates, and checks

Repository workflow specification:
- Feature branches and pull requests only; no direct implementation commits to `main`.
- PRs identify scope, linked task/requirements, validation evidence, budget/security impact, and rollback.
- Require owner review before merge; no AI collaborator or automation self-approves or merges its own change.
- Protect `main` with required PR review and checks where repository plan/settings support them. Current branch-protection configuration is **unverified** because the connected GitHub integration cannot read repository administration settings. Owner must inspect GitHub Settings.
- Existing Phase 2 dataset verification remains the provenance check; do not run full training on every PR.
- Phase 5 CI adds Python format/lint, unit tests, type checks, frontend lint/typecheck/build, dependency/security scan, migration checks, and deterministic smoke tests as code exists.
- Use pinned action versions/SHAs where practical, minimal workflow token permissions, and secrets only in protected environments.
- Full training is manual/scheduled, with concurrency cancellation and a concise run manifest.
- CI artifacts default to 7-day retention; never upload dataset archives, secrets, or large weights as routine PR artifacts.
- Deployment workflows require protected environment approval; public release remains owner-approved.

### Required checks by stage

| Stage | Checks |
|---|---|
| Documentation-only PR | Markdown lint/link checks when configured; changed-file review; no secrets/binaries |
| Backend PR (Phase 5+) | Format, lint, type/static check, pytest, migration validation, dependency audit |
| Frontend PR (Phase 5+) | Lint, typecheck, unit tests, production build |
| ML pipeline PR (Phase 7+) | Unit tests, dataset-validator fixtures, deterministic CPU smoke run; no full training |
| Release/deployment | All required CI green, security/dependency review, migration/rollback check, owner approval |

PR template and structured bug/feature issue forms have been added. Branch protection is recommended but not changed by this PR. Required check names should be configured only after workflows exist and pass.

See [CI/CD specification](CI_CD.md).

## 7. Cloud-only and ephemeral execution evidence

**Phase 3 evidence:** Phase 2 Fashion-MNIST validation completed on a GitHub-hosted Actions runner. Colab's official operational model is interactive/on-demand; CPU fallback, external persistence, and restart semantics are documented. The architecture does not require a local IDE, manual Drive upload, notebook uptime, or GPU.

**Not claimed:** No Vercel, Render, Supabase, or R2 account/service smoke test has been run, and no external resource was provisioned in Phase 3. Those integration tests are deferred to Phase 5, after the application skeleton and account access exist. This avoids creating unused cloud resources prematurely.

## 8. Owner-approved choices and deferred actions

The owner approved the zero-cost-first direction on 2026-11-30:
- GitHub Codespaces + Actions
- Google Colab Free
- Vercel Hobby for personal/non-commercial frontend
- Render Free for sleeping API preview
- Supabase Free PostgreSQL for development/demo metadata
- Cloudflare R2 Standard within free allowances
- No runtime AI provider for the initial foundation

Deferred:
- Account creation, service provisioning, secrets, and external integration smoke tests until Phase 5.
- Actual branch-protection settings until owner reviews repository settings and stable check names exist.
- Runtime AI provider selection until Phase 6 demonstrates a need.
- Any paid feature or expected spend; a separate explicit approval is required.

## 9. Phase 3 acceptance checklist

- [x] Select cloud IDE and interactive ML execution model.
- [x] Select frontend/backend hosting direction with free-tier limitations.
- [x] Select metadata database and artifact storage direction with recovery constraints.
- [x] Decide runtime AI is not required for the initial foundation; provider adapter deferred.
- [x] Document dated monthly cost model with ₹0 planned spend and ₹500 hard ceiling.
- [x] Define no-cost fallbacks and ephemeral worker recovery invariants.
- [x] Define CI, PR/review, branch protection, issue/PR templates, artifact retention, and security expectations.
- [x] Demonstrate cloud-only execution/recovery model using Phase 2 Actions evidence and documented Colab restart behavior.
- [x] Record owner approval of provider direction.
- [ ] Provision external free-tier services and run integration smoke tests — **deferred to Phase 5**, not required to close this architecture/selection phase; no service has been provisioned.

## 10. Phase gate

**Phase 3 decision and planning gate: complete.** Provider direction, cost policy, fallbacks, cloud-only operating model, and CI workflow specification are recorded and owner-approved. External service provisioning and integration smoke tests are intentionally deferred to Phase 5, where the application skeleton can use them. No paid service, API key, external cloud resource, or production deployment has been enabled.
