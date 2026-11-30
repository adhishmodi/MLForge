# CI/CD and GitHub Collaboration Specification

**Status:** Phase 3 approved specification; executable application checks are added in Phase 5 as code exists.

## Branch and review model

- `main` is the stable integration branch.
- Use short-lived feature branches named by scope (for example, `feat/`, `fix/`, `docs/`, `test/`).
- All implementation changes enter `main` through pull requests.
- PRs must identify scope, linked task/requirement, tests/evidence, budget/security impact, and rollback implications.
- Require owner review before merge. No automation or AI collaborator may self-approve or merge its own change.
- Enable GitHub branch protection/rulesets for `main` when the owner configures repository settings. Require PR review and the CI checks that actually exist. Do not configure required status checks before their workflows have stable names.
- Branch protection state is currently unverified because the connected integration cannot read repository administration settings.

## CI stages

| Stage | Required checks |
|---|---|
| Documentation-only | Markdown lint/link checks when configured; diff review; no secrets or binary artifacts |
| Backend (Phase 5+) | Formatting, lint, type/static checks, unit tests, API tests, migration validation, dependency/security scan |
| Frontend (Phase 5+) | Lint, typecheck, unit tests, production build |
| ML pipeline (Phase 7+) | Unit tests, dataset-validator fixtures, deterministic CPU smoke test; no full training on every PR |
| Release/deploy | All required checks green, security/dependency review, migration/rollback check, owner approval |

## Workflow security and cost

- Prefer GitHub-hosted standard runners for the public repository.
- Use minimal `GITHUB_TOKEN` permissions; set read-only by default and elevate only for a job that needs it.
- Pin third-party actions to immutable commit SHAs where practical.
- Do not execute untrusted PR code with write-capable secrets.
- Store secrets only in repository/environment secret stores; never commit `.env` files or print credentials.
- Use GitHub Environments and required reviewers for future deployment secrets.
- Keep CI artifacts for 7 days by default; never upload raw Fashion-MNIST archives, secrets, or large model weights as routine PR artifacts.
- Full training runs are manual or scheduled, use concurrency cancellation, and publish a concise run manifest.
- Do not configure paid larger runners or automatic paid fallbacks.

## Issue and pull-request templates

- Use the pull-request template for objective, scope, requirement links, test evidence, risk/budget impact, and rollback.
- Use structured issue forms for bugs and feature requests.
- Templates are prompts, not substitutes for review or acceptance testing.

## Implementation sequence

1. Phase 3: agree this specification and templates.
2. Phase 5: add backend/frontend quality workflows as code is introduced.
3. Phase 7: add deterministic CPU ML smoke checks.
4. Phase 9: add security, resilience, and end-to-end workflows.
5. Before first deployment: enable protected environment approvals and verify rollback.

## Acceptance

The repository has a documented branch/review policy and templates. Required CI names and branch rules must be enabled only once executable workflows exist and can be observed as passing.
