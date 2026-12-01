# Phase 4 — Final Architecture Decisions

**Status:** Owner-approved; merged to `main` through [PR #6](https://github.com/adhishmodi/MLForge/pull/6) on 2026-12-01.  
**Scope:** Documentation decision record only. No implementation, provisioning, billing, or deployment authorization.

## Decisions

| Area | Selected design | Reason / guardrail |
|---|---|---|
| Application shape | Modular monolith | One FastAPI app + PostgreSQL + separate worker; no microservices |
| Backend packaging | Single Python package at `src/mlforge` | Avoid duplicated source/contracts; `apps/web` remains separate |
| API contracts | Pydantic models are canonical; OpenAPI/JSON Schema generated | One schema source, contract tests catch drift |
| Authentication | Supabase Auth JWT; validate JWKS/issuer/audience/expiry; single-owner subject allowlist | Reuses approved Phase 3 platform; no app-managed passwords; no open registration |
| Worker execution | Owner-triggered manual Colab run package; scoped 15-minute one-attempt credential | Colab is ephemeral and not a queue; CPU path remains mandatory |
| Project lifecycle | Reversible archive; archived project read-only; physical deletion deferred | Preserve provenance and avoid destructive cascades |
| Retention | Metadata/events retained while owner account exists; unpinned artifacts 90 days; pinned artifacts retained until owner unpins/deletes; redacted operational logs 30 days | Reproducibility plus bounded object-storage use; cleanup implemented only in Phase 8 |
| Runtime AI | DisabledProvider by default; no provider SDK/key required for Phase 5 | Deterministic ML path does not require runtime LLM |
| Queueing | No durable queue/scheduler in first vertical slice | Add only after measured need and separate ADR |

## Canonical identity and status rules

- API `dataset_slug` is the public identifier; database `datasets.id` and `dataset_revisions.id` are UUIDs resolved server-side.
- `experiments.id` is `experiment_id` and worker `run_id`; `experiment_attempts.id` is `attempt_id`.
- Workflow statuses: `queued, planning, awaiting_approval, running, cancel_requested, succeeded, failed, cancelled`.
- Step statuses: `pending, running, succeeded, failed, skipped, cancelled`.
- Experiment statuses: `queued, running, succeeded, failed, cancelled`.
- Attempt statuses: `queued, running, cancel_requested, succeeded, failed, cancelled, interrupted`.
- Approval statuses: `pending, approved, rejected, expired, cancelled, consumed`.
- UTC timestamps, UUID resource IDs, versioned schemas, and SHA-256 canonical payload/spec hashes apply consistently.

## Manual worker security

A dispatch creates an immutable spec and one-attempt credential with a 15-minute expiry. Only the credential hash is stored. It can fetch that attempt's spec, post status/heartbeat, obtain scoped artifact upload authorization, and submit its result. It cannot call owner APIs or access other attempts. The owner launches the pinned worker in Colab and supplies the credential through runtime secret/input, never notebook source/logs. Expired or interrupted attempts are retried as new attempts.

## Phase 5 implementation gate

These decisions and Phase 4 contracts were confirmed by the owner through the merge of PR #6. Phase 5 implementation must follow them unless a reviewed ADR changes the baseline. Supabase Auth behavior and current free-tier quotas must be rechecked against official provider documentation before provisioning. This record does not authorize account creation, paid billing, external resources, or production release.
