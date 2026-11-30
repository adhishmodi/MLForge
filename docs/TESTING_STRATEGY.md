# Testing Strategy

## 1. Goals

Verify correctness, reproducibility, security, recoverability, and cost controls from individual functions through the full ML workflow.

## 2. Test layers

| Layer | Coverage |
|---|---|
| Unit | Dataset metadata parsing, validators, preprocessing, metrics, state transitions, budget calculations |
| Contract | Agent input/output schemas, tool schemas, API request/response schemas |
| Integration | Database repositories, artifact store adapter, provider adapters, worker/orchestrator handoff |
| ML pipeline | Download, integrity checks, split logic, baseline training, CNN training, evaluation |
| End-to-end | Create project → start workflow → approve if needed → execute → inspect results |
| Security | Authorization, secret redaction, path traversal, tool allowlists, prompt injection boundaries |
| Resilience | Worker interruption, provider timeout, duplicate requests, artifact upload failure, retry behavior |
| UI | Accessibility, responsive layouts, workflow status and error states |

## 3. Dataset tests

- Verify source metadata and expected dataset structure.
- Test download failures and retry behavior.
- Verify checksum when the upstream source publishes one.
- Validate image tensor shape and expected label range.
- Verify train/validation/test separation and deterministic split seed.
- Ensure test data is not used for fitting or hyperparameter selection.
- Test malformed, truncated, and unexpectedly large archives.

## 4. ML tests

- Confirm baseline and CNN accept the same normalized input contract.
- Verify training uses only training data.
- Verify model selection uses validation data only.
- Verify final metrics use the held-out test set once per selected model/configuration.
- Check metric calculations against small known examples.
- Verify reproducibility within documented tolerance; exact bitwise reproducibility may not be guaranteed across hardware/library versions.
- Test CPU execution as a required path; GPU is optional.

## 5. Agent tests

- Validate output schemas and malformed response handling.
- Verify role-based tool permissions.
- Verify agents cannot approve their own actions or bypass workflow state.
- Verify untrusted dataset text/model output cannot change tool policy.
- Confirm claims in agent summaries link to evidence from tools or persisted records.
- Test bounded retries and budget stops.

## 6. CI gates

Pull requests should run:
- Formatting and lint checks.
- Type/static checks where applicable.
- Backend unit and integration tests.
- Frontend tests and build.
- Dependency/security checks.
- Documentation link or markdown checks where practical.

Large model training should not run on every PR. Use small smoke tests in CI and schedule or manually trigger full Fashion-MNIST experiments in the cloud runtime.

## 7. Reporting

Record commit SHA, environment, dependency versions, test command, result, and known exclusions. Never report a test as passed unless it was executed successfully.
