# Agent Specifications

## 1. Purpose and design rule

Agents are specialized decision-support workers coordinated by the orchestrator. They use typed inputs/outputs and allowlisted tools. Agents do not own critical data transformations or final metric calculations; deterministic services do.

## 2. Initial agents

| Agent | Responsibility | Allowed tools | Must not |
|---|---|---|---|
| Orchestrator / Planner | Convert objective into a workflow plan and dependencies | Read project config, create plan, request approval | Execute arbitrary shell or bypass gates |
| Dataset Agent | Resolve Fashion-MNIST source and request data validation | Dataset registry lookup, download/validate tool | Change source silently or upload data to third parties |
| Data Quality Agent | Explain validation report and preprocessing recommendations | Read schema/profile report | Mutate raw data or invent validation results |
| ML Experiment Agent | Propose baseline/CNN configurations and request training | Submit validated training spec, inspect run state | Directly execute arbitrary code or alter test data |
| Evaluation Agent | Explain metrics and identify limitations | Read evaluator output, create report | Recalculate/modify authoritative metrics |
| MLOps Agent | Prepare packaging/deployment plan and health checks | Read artifacts/config, create deployment proposal | Publish or provision paid resources without approval |
| Review Agent | Review workflow outputs, documentation, and run provenance | Read-only access to reports and diffs | Merge PRs, approve its own actions, or suppress failures |

The initial implementation may combine some roles behind separate interfaces. Do not build seven independent autonomous services just to mirror this table.

## 3. Common agent contract

Every agent request includes:
- `task_id`, `workflow_id`, and correlation ID.
- Agent role and contract version.
- User objective and only the context required for the task.
- Explicit allowed tool list and permission scope.
- Relevant project/run configuration.
- Deadline and token/cost limits where supported.

Every response includes:
- `status`: completed, needs_input, blocked, or failed.
- `summary`: concise human-readable outcome.
- `structured_output`: schema-validated result.
- `evidence`: references to tool outputs, run IDs, or source metadata.
- `proposed_next_steps`.
- `warnings` and `errors`.
- Provider/model metadata where available, excluding secrets.

## 4. Permission model

- Read-only agents cannot write project settings or artifacts.
- Dataset download and ML execution are performed by deterministic tools after input validation.
- Agents may request actions; the orchestrator decides whether they are permitted.
- External side effects, paid resource usage, deployment publication, and repository merges require owner approval.
- No agent may approve an action it initiated.
- Tool arguments are schema-validated; output is treated as untrusted data.

## 5. Initial workflow assignment

1. Planner produces the workflow plan.
2. Dataset Agent requests the registered Fashion-MNIST download and validation.
3. Data Quality Agent interprets the deterministic validation report.
4. ML Experiment Agent proposes and submits baseline/CNN run specifications.
5. Worker trains models and evaluator produces authoritative metrics.
6. Evaluation Agent interprets the metrics and limitations.
7. MLOps Agent prepares (but does not publish) deployment artifacts.
8. Review Agent checks provenance, tests, and report completeness.

## 6. Failure handling

Agents must distinguish missing evidence from negative evidence. They must not claim a tool succeeded without a successful tool result. Provider failures, malformed outputs, timeouts, and budget limits are recorded as structured failures. Retries are bounded and cannot repeat non-idempotent actions without checking their prior outcome.

## 7. Evaluation criteria

Agent quality is assessed on schema compliance, grounded conclusions, correct tool selection, permission adherence, useful error reporting, cost, and reproducibility—not on verbosity or apparent autonomy.
