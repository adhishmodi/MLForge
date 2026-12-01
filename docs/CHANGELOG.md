# Changelog

All notable project changes are recorded here.

## [Unreleased]

### Added
- Started Phase 5 in PR #8 with the Codespaces backend scaffold, FastAPI health/readiness endpoints, structured request logging, starter tests, backend CI, and cloud setup guide.
- Added Phase 5 PostgreSQL persistence in PR #9: 14 SQLAlchemy tables, Alembic initial migration, async session wiring, PostgreSQL readiness, and Supabase JWKS JWT verification with a single-owner allowlist.


### Changed
- Marked Phase 4 complete after owner approval and merge of PR #6 (2026-12-01); Phase 5 Application Foundation is now the next milestone.
- Updated the roadmap, task checklist, documentation index, and root README to reflect the merged Phase 4 baseline.
- Corrected the Phase 4 final-decision status from proposed to owner-approved.

### Added
- Phase 4 implementation design, API contracts, relational schema/ERD, worker/run contracts, agent/tool contracts, P0 requirement traceability matrix, and final architecture decisions.

### Added
- Phase 3 CI/CD collaboration specification, pull-request template, and structured bug/feature issue forms.
- Phase 3 accepted zero-cost-first topology, cost worksheet, no-cost recovery matrix, and ADR-009 through ADR-011.
- Phase 3 dated cloud and AI ecosystem decision record, including approved topology, Codespaces, Colab, hosting, PostgreSQL, object storage, runtime AI deferral, budget, CI, and recovery plan.
- Initial MLForge repository overview.
- Phase 1 documentation baseline covering project brief, requirements, architecture, agent contracts, AI collaboration, technology stack, database, API, security, development workflow, testing, deployment, tasks, and decisions.
- Fashion-MNIST recorded as the selected initial benchmark.
- Phase 2 Fashion-MNIST dataset catalog and machine-readable registry.
- Pinned upstream retrieval revision, published checksum manifest, and standard-library validation tool.
- Cloud GitHub Actions workflow for downloading and validating the four official IDX archives.
- Actual cloud verification report with archive sizes, checksums, IDX metadata, class distribution, and run provenance.

### Changed
- Phase 3 marked complete in the execution blueprint and task checklist; external service smoke tests deferred to Phase 5 before provisioning/integration.
- Phase 1 marked complete following merge of PR #1.
- Phase 2 marked complete after GitHub Actions run #3 downloaded all four archives and passed all 11 validation assertions.

### Notes
- Dataset binaries remain outside Git.
- Cloud verification used ephemeral GitHub-hosted runner storage; no manual Drive upload or local environment was used.
- No paid infrastructure or production deployment was provisioned.
- The validation report confirms dataset integrity and structure; model training belongs to a later phase.
