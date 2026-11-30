# Project Brief

**Project:** MLForge  
**Status:** Proposed baseline — Phase 1  
**Product type:** Cloud-first agentic ML engineering platform

## 1. Vision

MLForge helps a user move from a machine-learning objective and a dataset to a traceable, reproducible experiment. A workflow orchestrator coordinates specialized AI agents while deterministic Python components perform data validation, preprocessing, training, evaluation, and artifact handling.

The platform is an engineering workbench, not simply a chatbot that emits code. Each workflow should expose its plan, inputs, configuration, execution state, outputs, and review history.

## 2. Problem

Learning and prototyping ML projects often involves disconnected notebooks, manual preprocessing, inconsistent experiment settings, undocumented model comparisons, and fragmented AI assistance. MLForge aims to make this process structured, observable, and repeatable.

## 3. Target users

- Primary: the project owner, using MLForge as an AI/ML engineering portfolio project.
- Secondary: students and developers experimenting with small, public datasets.
- Not intended initially for regulated, safety-critical, or high-stakes decision-making.

## 4. Initial benchmark

Fashion-MNIST is the sole committed benchmark for the first vertical slice.

- 70,000 grayscale images: 60,000 training and 10,000 test examples.
- Image shape: 28 × 28 pixels.
- 10 clothing categories.
- The standard dataset split must be preserved.
- Training data may be split into train/validation subsets using a documented, reproducible seed.
- The test split is held out for final evaluation and must not influence training or hyperparameter selection.
- Download directly into ephemeral cloud runtime storage; never commit dataset binaries or require a manual Google Drive upload.
- Record source, version/retrieval details, checksum when available, license/attribution, and preprocessing configuration.

Dataset facts and exact distribution/checksum details must be verified against the selected upstream source when implementing the downloader. This brief does not claim that a live download has been tested.

## 5. Product outcomes

1. A user can create a project and define an ML objective.
2. MLForge can produce a reviewable workflow plan.
3. A dataset can be fetched and validated reproducibly.
4. A CPU-capable baseline and a small CNN can be trained.
5. Runs can be compared using consistent metrics and configurations.
6. Agents can explain results and suggest next steps while tool execution remains controlled.
7. Results and artifacts can be inspected after the compute runtime ends, subject to configured retention.

## 6. Scope

### In scope for the first release

- Fashion-MNIST image classification.
- Dataset registry and runtime download/validation.
- Baseline classifier and compact CNN.
- Reproducible run configuration and seeded experiments.
- Classification metrics, confusion matrix, and per-class results.
- Agent-assisted planning, data inspection, experiment orchestration, and result review.
- Experiment metadata and artifact references.
- Cloud-first development, execution, and deployment.
- Human approval for sensitive actions.

### Out of scope initially

- Arbitrary user-uploaded datasets and arbitrary code execution.
- Large-scale distributed training or mandatory GPU workloads.
- Production model serving for external customers.
- Multi-tenant billing, teams, and enterprise RBAC.
- High-stakes predictions or claims of production-grade fairness.
- Automatic merges, automatic public releases, or paid-resource provisioning.
- Supporting every ML framework or dataset format.

## 7. Constraints

- Cloud-only development; no local setup is required.
- Initial target spend: ₹500/month maximum, including hosting, storage, model APIs, and any other paid services.
- Prefer free tiers, but do not assume free-tier availability, quotas, or uninterrupted sessions.
- CPU is the guaranteed execution baseline. GPU is optional and opportunistic.
- No manual dataset upload to Google Drive.
- GitHub is the source of truth for code, documentation, issues, and review.
- ChatGPT, Gemini/AI Studio, and DeepSeek Harness are external development collaborators. The application’s runtime AI provider integrations must remain replaceable and must not depend on these assistants being connected to the repository.

## 8. Success measures

- A new Fashion-MNIST run can be reproduced from its recorded configuration and dataset provenance.
- The pipeline validates input shape, label range, split integrity, and data integrity before training.
- Baseline and CNN results are compared on the same held-out test set.
- Metrics, model configuration, software versions, and artifact references are persisted.
- Agent actions are traceable and tool permissions are enforced.
- The main workflow can complete on CPU within practical free-runtime limits.
- No dataset binaries or secrets are committed.
- Monthly paid usage remains within the approved ₹500 cap.

## 9. Risks

| Risk | Mitigation |
|---|---|
| Free cloud runtime disconnects | Treat compute as ephemeral; checkpoint and persist metadata/artifacts |
| GPU unavailable | CPU baseline and compact CNN; GPU only accelerates optional runs |
| API/model costs exceed budget | Provider limits, usage tracking, hard stop/approval thresholds |
| Agent produces unsafe or incorrect actions | Tool allowlists, schemas, validation, approval gates |
| Dataset source changes | Version/provenance metadata, checksum verification, documented source |
| Scope expands too early | One dataset and one end-to-end vertical slice before extensions |

## 10. Release philosophy

Deliver a small, complete, testable vertical slice before adding datasets, advanced agent autonomy, or production-scale infrastructure.