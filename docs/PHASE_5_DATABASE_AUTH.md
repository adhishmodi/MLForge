# Phase 5 — Database and Authentication Foundation

## Scope

This implementation follows the owner-approved Phase 4 contracts:

- PostgreSQL is the source of truth for application metadata.
- SQLAlchemy 2 async sessions use \`asyncpg\`.
- Alembic is the only schema-change path.
- Supabase Auth access tokens are verified server-side with asymmetric JWKS keys.
- The first release is single-owner: a valid JWT is still forbidden unless its \`sub\` equals \`MLFORGE_OWNER_SUBJECT\`.
- No application passwords, open registration, browser service-role key, or stored provider token.

## Database schema

The initial Alembic revision creates the complete Phase 4 relational schema:

\`users\`, \`projects\`, \`datasets\`, \`dataset_revisions\`, \`workflows\`, \`workflow_steps\`, \`workflow_events\`, \`approvals\`, \`experiments\`, \`experiment_attempts\`, \`metrics\`, \`artifacts\`, \`agent_invocations\`, and \`usage_records\`.

UUID primary keys, UTC timestamps, JSONB payloads, foreign keys, uniqueness, check constraints, and query indexes are defined in SQLAlchemy models and the initial migration. Ownership is represented through \`projects.owner_id\`; child records use restrictive foreign keys so audit/provenance data is not silently cascade-deleted. Project archive is a status/timestamp change; no physical delete endpoint is added here.

Apply migrations only to an explicitly configured non-production database:

\`\`\`bash
alembic upgrade head
alembic current
\`\`\`

The initial migration is reversible with \`alembic downgrade base\` in a disposable test database. Never run downgrade against valuable data without a verified backup and owner approval.

## Database configuration

Set \`MLFORGE_DATABASE_URL\` in the Codespaces secret/environment configuration to a PostgreSQL URL using the async driver:

\`postgresql+asyncpg://USER:PASSWORD@HOST:5432/DATABASE\`

Do not put real credentials in \`.env.example\`, Git, issue comments, or CI logs. The CI workflow starts an ephemeral PostgreSQL 16 service, applies migrations, and runs integration checks; it does not connect to a personal Supabase project.

\`/healthz\` checks process liveness only. \`/readyz\` now executes \`SELECT 1\` and returns 503 if PostgreSQL is absent or unavailable. It does not reveal connection strings or database errors.

## Supabase JWT configuration

Configure the following values in the approved runtime secret/environment store:

- \`MLFORGE_SUPABASE_JWKS_URL\`: project JWKS endpoint, normally \`https://PROJECT_REF.supabase.co/auth/v1/.well-known/jwks.json\`.
- \`MLFORGE_SUPABASE_ISSUER\`: project auth issuer, normally \`https://PROJECT_REF.supabase.co/auth/v1\`.
- \`MLFORGE_SUPABASE_AUDIENCE\`: normally \`authenticated\`.
- \`MLFORGE_OWNER_SUBJECT\`: the one Supabase Auth user UUID allowed to use the first release.

The API accepts an \`Authorization: Bearer <access-token>\` header. Verification checks the JWT signature against a cached JWKS key, permits only asymmetric \`ES256\`, \`RS256\`, or \`EdDSA\` algorithms, and validates \`iss\`, \`aud\`, \`exp\`, and \`sub\`. Unknown key IDs trigger one JWKS refresh. Tokens are never written to logs or persisted by MLForge.

A correctly signed token belonging to any subject other than the configured owner receives 403. Missing/invalid tokens receive 401. If auth configuration is absent, protected routes fail closed with 503. A Supabase service-role key is not needed by the API for JWT verification and must never be exposed to the browser.

No Supabase project has been created or modified by this PR. No real auth credentials are present in CI; JWT tests use generated ephemeral RSA keys and a mocked JWKS HTTP response.

## Browser session boundary

This PR establishes a stateless bearer-token API boundary only. The frontend login/session transport, refresh behavior, and browser storage policy must be implemented and reviewed with the React frontend in the next Phase 5 work package. Do not store tokens in localStorage or expose service-role credentials.

## Verification

The backend CI workflow:

1. Starts a disposable PostgreSQL 16 service.
2. Installs the pinned backend dependencies.
3. Runs Ruff formatting/lint and mypy.
4. Applies \`alembic upgrade head\`.
5. Runs unit tests for JWT signature/claims/owner authorization.
6. Runs PostgreSQL integration tests for schema creation, readiness, and owner foreign-key enforcement.

No live database migration, Supabase project setup, public endpoint, or deployment is performed by CI.

**CI evidence (2026-12-01):** Backend foundation run #42 passed. Ruff formatting/lint and mypy passed; Alembic upgrade, model parity, downgrade/upgrade, and PostgreSQL integration passed; pytest reported **12 passed** with one upstream Starlette/AnyIO deprecation warning. Fashion-MNIST verification run #45 also passed.
