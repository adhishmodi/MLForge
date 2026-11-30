# Development Workflow

## 1. Source of truth

GitHub repository, issues, pull requests, and reviewed documentation are authoritative. Chat conversations are not a substitute for updating project artifacts.

## 2. Branch model

- `main`: reviewed, stable integration branch.
- Short-lived branches: one feature, fix, or documentation task.
- Suggested prefixes: `docs/`, `feat/`, `fix/`, `test/`, `chore/`.

Do not commit unfinished work directly to main after the initial repository bootstrap.

## 3. Issue-first development

Every implementation task should have:
- Problem statement and intended outcome.
- Relevant requirement IDs.
- Scope and exclusions.
- Acceptance criteria.
- Test plan.
- Dependencies and risk.
- Owner/assistant assignment.

## 4. Pull request requirements

Every PR includes:
- Summary and motivation.
- Requirements addressed.
- Files/components changed.
- Tests run and results (do not claim unrun tests).
- Screenshots for material UI changes.
- Migration, security, cost, and deployment impact.
- Known limitations and follow-up work.

## 5. Review and merge

- Keep PRs focused and reasonably small.
- Run relevant automated checks.
- Review the full diff and changed files.
- Resolve review comments and verify CI after the final changes.
- The project owner approves and merges.
- Assistants must not merge, publish releases, or change production settings without explicit instruction.

## 6. Concurrent AI contributors

- Assign separate issues and branches.
- Avoid simultaneous edits to the same file.
- Re-read the latest branch/PR before continuing.
- If overlapping changes occur, stop and coordinate rather than overwriting.
- Record handoff context in the issue or PR.

## 7. Commit conventions

Use concise imperative messages, for example:
- `docs: define initial MLForge requirements`
- `feat: add Fashion-MNIST dataset registry`
- `test: cover dataset integrity validation`

## 8. Definition of done

A task is done when acceptance criteria are met, tests are run and reported, documentation is updated, no secrets or large data files are included, and the change is reviewed. A merged PR is not implied by a task being implemented.
