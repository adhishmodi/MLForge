# Phase 3 — Cloud and AI ecosystem research

**Status:** Research baseline prepared; owner decisions and remaining acceptance evidence are pending  
**Research date:** 2026-11-30  
**Budget constraint:** ₹500/month maximum paid spend; target ₹0 until a paid need is approved  
**Benchmark:** Fashion-MNIST only

> This is a dated comparison, not authorization to create accounts, provision infrastructure, enable billing, or publish a deployment. Recheck terms before implementation.

## 1. Executive recommendation (provisional)

| Concern | Candidate | Role and caveat |
|---|---|---|
| Source control / CI | GitHub + GitHub Actions | Public-repository standard runners are free; keep artifacts short-lived and exclude dataset/model binaries from Git |
| Cloud development | GitHub Codespaces | Use 2-core machine; personal Free allowance is 120 compute hours and 15 GB-month storage |
| Interactive ML | Google Colab Free | On-demand CPU-first notebooks; GPU and uninterrupted sessions are not guaranteed |
| Frontend | Vercel Hobby | Static React/Vite frontend; confirm personal/non-commercial plan terms |
| Backend preview | Render Free | FastAPI preview only; sleeps after 15 minutes idle and has ephemeral filesystem |
| Metadata DB | Supabase Free | PostgreSQL; 500 MB quota and inactivity pause after low activity |
| Artifact storage | Cloudflare R2 Standard | Candidate for model/report/plot objects; 10 GB-month free storage and no internet egress charge |
| Runtime AI | No provider initially | Keep provider-neutral adapter; enable only after Phase 6 evaluation and explicit approval |

This topology is provisional. Free preview services can sleep or pause, so it is suitable for development/demo use, not an always-on production SLA.

## 2. Cloud development and collaboration

### GitHub Codespaces
- GitHub Free personal accounts include 120 compute hours and 15 GB-month storage per month.
- Compute is measured in core-hours: a 2-core machine consumes 2 core-hours per active hour. If used alone, the included compute allowance equates to about 60 active hours on a 2-core machine.
- Default idle timeout is 30 minutes; reduce it and stop/delete Codespaces after use.
- If included usage is exhausted and no payment method is configured, billable use is blocked.
- Recommendation: Codespaces for editing, tests, API/frontend work, and smoke tests; not long model training.

Official sources:
- https://docs.github.com/en/billing/concepts/product-billing/github-codespaces
- https://docs.github.com/en/codespaces/troubleshooting/troubleshooting-included-usage

### Google Colab
- Colab Free provides hosted notebooks and free compute resources.
- Resource availability, GPU type, VM lifetime, idle timeout, and usage limits fluctuate; no GPU or uninterrupted session is guaranteed.
- Colab is interactive/ephemeral, not a persistent API host, scheduler, or durable queue.
- Recommendation: optional interactive training and experiments only. CPU remains mandatory; persist metadata/artifacts outside the runtime and make retries safe.

Official sources:
- https://research.google.com/colaboratory/faq.html
- https://research.google.com/colaboratory/intl/en-GB/faq.html

## 3. Hosting comparison

| Option | Suitable role | Free-tier behavior / risk | Assessment |
|---|---|---|---|
| Vercel Hobby | Static React/Vite frontend | $0 plan with usage limits; intended for personal projects; confirm use terms | Preferred frontend candidate |
| Render Free | FastAPI preview | Sleeps after 15 minutes idle; wake-up may take about a minute; filesystem is ephemeral | Temporary preview only |
| Cloudflare Pages | Static frontend alternative | Verify current build/function limits and integration before choosing | Backup candidate |
| Paid always-on hosts | Persistent API | Requires paid usage and may exceed budget | Defer |

Sources:
- https://vercel.com/pricing
- https://vercel.com/docs/plans/hobby
- https://vercel.com/docs/limits
- https://render.com/docs/free
- https://render.com/docs/faq

Render Free Postgres is not a durable choice: its free databases expire after 30 days. Use a separate managed database for persistent metadata.

## 4. Database and artifact storage

### Supabase Free — PostgreSQL candidate
- Free tier currently lists 500 MB database size per project and 5 GB egress.
- Free projects can pause after a week of low database activity.
- Free tier does not include automatic backups or point-in-time recovery.
- Documentation also describes a fixed 2 GB disk on Free; the 500 MB database quota is a separate plan quota.
- Recommendation: development/demo metadata only. Export before schema changes or significant test data; do not store datasets or model binaries in PostgreSQL.

Sources:
- https://supabase.com/pricing
- https://supabase.com/kb/faqs/platform/free-project-pausing
- https://supabase.com/docs/guides/platform/database-size

### Cloudflare R2 Standard — artifact candidate
- Standard storage beyond the allowance: $0.015/GB-month.
- Free monthly allowance: 10 GB-month storage, 1 million Class A operations, and 10 million Class B operations.
- Internet egress is free. Infrequent Access has retrieval fees and does not receive the Standard free tier.
- Recommendation: Standard storage for model weights, plots, reports, and checkpoints if durable artifact storage is needed. Store checksums, size, content type, run ID, and access policy in metadata. Confirm billing prerequisites before enabling.

Source: https://developers.cloudflare.com/r2/pricing/

## 5. Runtime AI provider strategy

ChatGPT, Gemini/AI Studio, and DeepSeek Harness remain development collaborators, not deployed runtime dependencies.

| Provider | Current evidence | Implication |
|---|---|---|
| Gemini Developer API | Pricing page lists a free tier for selected models; free-tier content may be used to improve Google products | Experiment candidate; do not send secrets or raw dataset data; verify model availability, limits, and terms |
| DeepSeek API | Official rate card is token-priced and lists JSON output/tool calls; rates vary by model and peak/off-peak period | Potential low-cost option, not guaranteed free; meter and cap usage |
| OpenAI API | API billing is separate from ChatGPT subscription; pricing must be checked at implementation | Adapter candidate only; ChatGPT plan does not imply API credits |

Sources:
- https://ai.google.dev/gemini-api/docs/pricing
- https://api-docs.deepseek.com/quick_start/pricing/
- https://platform.openai.com/docs/pricing

Recommendation:
1. Do not enable runtime model APIs during Phase 5 foundation work.
2. Keep a provider-neutral interface with typed request/response schemas and explicit model IDs.
3. In Phase 6, benchmark one provider first using synthetic/non-sensitive prompts.
4. Record provider/model, token counts, estimated cost, latency, retries, and failure category.
5. Enforce per-run and monthly budgets in application code; stop calls at the configured limit.
6. Paid calls remain disabled until the owner approves provider and budget.
7. Deterministic tools own validation, preprocessing, training, metrics, and artifact writes.

## 6. Budget and operating model

The ₹500/month ceiling is a hard maximum, not a target. Initial target is ₹0 recurring spend.

| Cost area | Proposed usage | Planned paid spend | Control |
|---|---|---:|---|
| GitHub / Actions | Public-repository standard runners; short retention | ₹0 | Avoid larger runners and paid add-ons |
| Codespaces | Stay within personal allowance | ₹0 | 2-core machine, short idle timeout |
| Colab | Free interactive runtime | ₹0 | CPU required; no paid compute |
| Frontend | Vercel Hobby if terms fit | ₹0 | Stay within included quotas |
| API preview | Render Free | ₹0 | Accept cold starts; no upgrade |
| Database | Supabase Free | ₹0 | Watch quota and pause behavior |
| Artifacts | R2 Standard within free allowance | ₹0 | Monitor usage; no paid overages without approval |
| Runtime AI | Disabled initially | ₹0 | Feature flag off; later app/provider caps |
| **Total** | **Free-tier-only first iteration** | **₹0 planned** | **Stop before unapproved paid usage** |

This is a target estimate, not a guarantee. It excludes taxes, exchange-rate changes, quota changes, and optional upgrades. Unmeasurable paid paths remain disabled.

Controls:
- No billing or paid-resource provisioning as part of this phase.
- Record estimated provider and infrastructure usage.
- Use provider spending limits where available, but do not rely on them alone.
- Alert at 50%, 80%, and 100% of the ₹500 ceiling.
- Block optional AI calls and paid compute at the configured ceiling.
- Maintain a zero-cost fallback for every essential workflow.
- Recheck prices, quotas, and terms immediately before implementation.

## 7. CI and repository workflow proposal

- Protect main with pull-request review and required CI checks where repository settings/plan support them.
- Use short-lived feature branches; do not push implementation directly to main.
- PR checks: Python formatting/lint/tests, frontend lint/typecheck/build when present, dependency/security scan, and documentation checks where practical.
- Use small deterministic smoke tests in PR CI; do not run full Fashion-MNIST training on every PR.
- Run full training manually or on an explicitly scheduled workflow with concurrency controls and owner-visible summaries.
- Public-repository standard GitHub-hosted runner usage is free; private-repository included usage and artifact storage are quota-limited.
- Keep workflow artifacts short-lived (7–14 days); never upload secrets or raw dataset archives.
- Use protected deployment environments for future deployment secrets and release workflows.
- Merges, public releases, and production deployments remain owner-approved.

Sources:
- https://docs.github.com/en/actions/concepts/billing-and-usage
- https://docs.github.com/en/billing/reference/product-usage-included
- https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets

## 8. Proposed topology

Owner / AI collaborators → GitHub repository and PRs → GitHub Actions CI

Codespaces → cloud development

Vercel static frontend → Render FastAPI preview → Supabase PostgreSQL

FastAPI → Cloudflare R2 artifacts

On-demand ML execution → Colab CPU-first runtime → pinned Fashion-MNIST upstream source

FastAPI → optional provider adapter (Gemini / DeepSeek / OpenAI), disabled initially

Topology assumptions:
- Colab is an execution option, not a persistent worker until authenticated invocation and callback are proven.
- Initially ML execution may be manually launched in Colab and return a validated result manifest.
- The frontend/API/database/artifact combination is provisional and may be simplified after smoke testing.
- This document does not provision any service.

## 9. Open decisions requiring owner approval

1. Approve/reject Vercel + Render preview + Supabase + R2 + Colab as candidate topology.
2. Confirm whether a sleeping Render API is acceptable for the portfolio demo.
3. Approve Supabase Free for initial metadata, including inactivity pause and no-backup limitations.
4. Approve Cloudflare R2 as artifact candidate and its account/billing prerequisites.
5. Confirm runtime AI remains disabled until Phase 6 evaluation.
6. Confirm whether GitHub rulesets/required checks should be configured; this report changes no repository settings.

## 10. Phase 3 remaining acceptance work

- [x] Verify Codespaces and Colab quotas/runtime constraints from official sources.
- [x] Compare frontend/backend hosting and persistent API availability.
- [x] Compare database and object storage, including retention and egress.
- [x] Compare runtime AI providers and define provider-neutral adapter direction.
- [ ] Complete usage-based monthly cost worksheet after expected request volume, retention, and runtime hours are estimated.
- [ ] Confirm no-cost fallbacks and recovery procedure for each selected component.
- [ ] Finalize dated topology and CI/checks specification.
- [ ] Obtain owner approval for proposed providers and any paid usage.
- [ ] Perform safe free-tier smoke tests after approval and account access.

## 11. Phase gate

Phase 3 remains **in progress**. Research comparison is complete, but provider selections, usage-based cost estimates, owner approvals, and safe smoke tests are outstanding. Do not mark Phase 3 complete or begin Phase 4 until the acceptance criteria in DETAILED_PHASES.md are satisfied.