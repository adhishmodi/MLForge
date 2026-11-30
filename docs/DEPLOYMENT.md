# Deployment and Cloud Operations

**Status:** Phase 3 provider direction approved 2026-11-30; provisioning deferred to Phase 5.

## 1. Constraints

- Cloud-only development and operation.
- Target paid spend: ₹500/month maximum.
- No local machine dependency.
- No manual Google Drive dataset upload.
- CPU-compatible execution is mandatory; GPU is optional.
- Free-tier limits and availability must be verified at implementation time.

## 2. Environment separation

- **Development:** cloud IDE/Codespaces, test database, mock providers.
- **Preview:** isolated preview deployment and non-production data.
- **Production/demo:** owner-approved deployment, restricted credentials, budget alerts, and limited data retention.

Never reuse production secrets in development or preview.

## 3. Proposed topology

- Frontend: Vercel Hobby for personal, non-commercial portfolio use only.
- Backend preview: Render Free Web Service; expect 15-minute idle sleep, cold starts, and ephemeral filesystem.
- Database: Supabase Free PostgreSQL for development/demo metadata; export regularly and expect inactivity pause.
- ML execution: Google Colab Free, CPU-first and manually/on-demand; never assume GPU or notebook uptime.
- Artifacts: Cloudflare R2 Standard, private objects within free allowances.
- Cloud development and CI: GitHub Codespaces and GitHub Actions standard hosted runners.
- Runtime AI: no provider enabled initially; provider-neutral adapter deferred to Phase 6.

The approved topology and dated quotas are recorded in [PHASE_3_ECOSYSTEM_RESEARCH.md](PHASE_3_ECOSYSTEM_RESEARCH.md). Recheck terms before provisioning; do not assume any named service is permanently free.

## 4. Ephemeral compute model

Colab is suitable for interactive/on-demand ML execution, not as an always-on production server or durable job queue. A runtime may disconnect or become unavailable. Therefore:
- Keep workflow state in the backend database.
- Make worker tasks restartable.
- Persist checkpoints and artifacts to approved storage.
- Store dataset provenance so data can be re-downloaded.
- Do not rely on a notebook process to deliver permanent API availability.

## 5. Budget controls

The ₹500 target is a hard planning constraint, not a prepaid allowance. Before enabling a service:
1. Record its free quota and paid pricing source/date.
2. Estimate monthly usage.
3. Define alerts and hard limits where available.
4. Disable idle resources and configure storage cleanup.
5. Obtain owner approval if any paid spend is expected.

Track model API usage, hosting, database, storage, egress, and compute. If usage cannot be measured reliably, disable the paid path by default.

## 6. Deployment process

1. Merge reviewed code to main (owner action).
2. CI must pass.
3. Deploy to preview and run smoke tests.
4. Review environment variables and secrets.
5. Confirm estimated spend remains within budget.
6. Obtain owner approval for public production/demo release.
7. Deploy and verify health, logs, and workflow creation.
8. Document rollback procedure and deployment revision.

## 7. Operational controls

- Health and readiness endpoints.
- Structured logs with correlation IDs.
- Error and resource monitoring.
- Database backups/export plan.
- Artifact retention and cleanup.
- Rate limits and provider usage caps.
- Rollback to a known-good revision.

## 8. Deferred decisions and provisioning gate

Hosting/database/artifact direction is approved at the free-tier planning level. Region selection, account provisioning, secrets, worker integration, monitoring provider, and runtime AI model remain deferred to implementation phases. No resource is provisioned by this document. Paid features require fresh explicit approval.
