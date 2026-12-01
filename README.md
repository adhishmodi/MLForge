# MLForge

**An agentic machine-learning engineering platform for reproducible, end-to-end ML workflows.**

MLForge is a cloud-first portfolio project that coordinates specialized AI agents and deterministic ML tooling to turn a dataset and an experiment goal into a reproducible machine-learning workflow: data validation, preprocessing, training, evaluation, comparison, and deployment preparation.

 > **Current status:** Phases 1–4 are complete. Phase 5 — Application Foundation — is in progress on PR #9. The backend scaffold, PostgreSQL schema/migrations, and Supabase JWT owner-authentication foundation are being implemented; frontend, project CRUD, and deployment work remain pending.

## Project goals
- Orchestrate specialized agents through explicit, inspectable workflows.
- Build reproducible ML experiments with tracked configurations, metrics, artifacts, and provenance.
- Demonstrate classical ML and lightweight deep learning using a deliberately small benchmark.
- Keep development and execution cloud-based; do not require a local development environment or manual Google Drive dataset uploads.
- Stay within an initial target operating budget of **₹500/month**, preferring free tiers and requiring approval before any paid usage.
- Keep human approval at consequential boundaries such as merging code, publishing deployments, and enabling paid resources.

## Initial benchmark
**Fashion-MNIST** is the selected initial benchmark dataset. It contains 28×28 grayscale clothing images across 10 classes. Its four official archives have been downloaded and validated in a cloud GitHub Actions runner; the dataset is not committed to Git or manually uploaded to Google Drive.

See [the Fashion-MNIST dataset catalog](docs/datasets/FASHION_MNIST.md) and [the completed cloud verification report](docs/datasets/VERIFICATION_REPORT.md).

## Planned capabilities
1. Dataset registration, download, integrity checks, and schema validation.
2. Reproducible preprocessing and experiment configuration.
3. Baseline and CNN training workflows.
4. Evaluation, confusion matrices, and model comparison.
5. Agent-assisted planning, execution, review, and reporting.
6. Experiment, model, and artifact tracking.
7. Deployment preparation with explicit human approval.

## Development principles
- Documentation-first; requirements and architecture are reviewed before implementation.
- Cloud-only workflow, with ephemeral compute treated as disposable.
- CPU-compatible baseline and fallback paths; GPU is optional, never assumed.
- Provider-agnostic AI integrations; ChatGPT, Gemini, and DeepSeek are development collaborators, not hard-coded runtime dependencies.
- Deterministic tools perform data processing, training, metrics, and file operations; agents propose and coordinate actions.
- Least privilege, secret hygiene, tests, and traceable decisions.
- No automatic merge or production deployment without user approval.

## Documentation
See [docs/README.md](docs/README.md) for the documentation index, dataset registry, project decisions, and roadmap.

## License
No license has been selected yet. Until a license is added, all rights are reserved by the repository owner. Dataset terms are separate and must be respected independently.
