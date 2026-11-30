# Deployment and Cloud Operations

**Status:** Proposed; provider selection is intentionally deferred until Phase 3.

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

- Frontend: static or managed frontend hosting.
- Backend: persistent Python application hosting.
- Database: managed PostgreSQL with backup/export strategy.
- ML execution: on-demand Colab or approved cloud worker.
- Artifacts: object storage with access controls and lifecycle rules.
- AI providers: optional APIs behind provider adapters.

The final providers will be chosen only after reviewing current pricing, free quotas, regional availability, cold-start/runtime constraints, and integration fit. Do not assume that any named service is permanently free.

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

## 8. Open decisions

Hosting vendor, region, database tier, artifact store, worker execution mechanism, and monitoring provider are Phase 3 decisions. No infrastructure should be provisioned as a consequence of this document alone.
