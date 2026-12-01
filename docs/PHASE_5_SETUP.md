# Phase 5 — Cloud Development Setup

This guide establishes the supported cloud-only development path for the first backend foundation slice.

## Supported environment

- GitHub repository and feature branches are the source of truth.
- GitHub Codespaces is the development environment.
- GitHub Actions runs automated checks on pull requests and pushes to `main`.
- Python 3.11 is the pinned backend runtime for this slice.
- The backend is installed from the repository's `pyproject.toml`.

No local IDE, local database, manual dataset upload, or cloud resource provisioning is required for this foundation slice.

## Start a Codespace

1. Open the MLForge repository on GitHub.
2. Select **Code → Codespaces → Create codespace on** the `main` branch (or the current approved feature branch).
3. Wait for the Dev Container to finish its post-create command.
4. Copy `.env.example` to `.env` only if local development settings need to be overridden. Keep real credentials out of the repository and Codespaces logs.
5. Run the checks below from the Codespaces terminal.

The Dev Container installs the project and development tools from pinned direct dependencies. Transitive dependency lock generation is intentionally deferred until the repository adopts and validates a committed lockfile strategy; do not claim a fully reproducible transitive lock at this stage.

## Run the API

```bash
uvicorn mlforge.main:app --reload --host 0.0.0.0 --port 8000
```

Open the forwarded port's `/healthz`, `/readyz`, or (in development only) `/docs` endpoint.

## Database migrations

When an approved non-production PostgreSQL URL is configured, apply the schema with `alembic upgrade head`. Never point this command at production or an unapproved database. See [Phase 5 database and authentication](PHASE_5_DATABASE_AUTH.md).

## Quality checks

```bash
ruff format --check src tests migrations
ruff check src tests migrations
mypy src
pytest -q
```

The same checks run in GitHub Actions. The workflow does not train Fashion-MNIST or call paid model APIs.

## Environment and secrets

- `.env.example` contains placeholders only.
- Never commit `.env`, tokens, database URLs, Supabase service-role keys, or private object-store credentials.
- Runtime AI is not configured or required.
- Database models, Alembic migrations, PostgreSQL readiness, and Supabase JWT verification are documented in [PHASE_5_DATABASE_AUTH.md](PHASE_5_DATABASE_AUTH.md). The frontend session transport and project CRUD remain in the next Phase 5 work package.

## Current readiness boundary

`/healthz` reports process liveness. `/readyz` performs a PostgreSQL `SELECT 1` check and returns 503 when the database is unconfigured or unavailable. It does not claim Supabase Auth or R2 availability.

## Budget and deployment

This setup uses the GitHub Codespaces allowance and GitHub Actions; actual availability depends on the account's current quota. No Supabase, Render, Vercel, or Cloudflare resource is created by this guide. No paid usage, deployment, or production setting is enabled.
