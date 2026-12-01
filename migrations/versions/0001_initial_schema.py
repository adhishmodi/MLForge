"""Create the complete Phase 4 relational schema.

Revision ID: 0001_initial_schema
Revises:
"""
# ruff: noqa: E501

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create all canonical Phase 4 metadata tables and indexes."""
    uuid = postgresql.UUID(as_uuid=True)
    jsonb = postgresql.JSONB(astext_type=sa.Text())
    now = sa.text("now()")

    op.create_table(
        "users",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("identity_subject", sa.String(255), nullable=False, unique=True),
        sa.Column("email", sa.String(320)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
    )
    op.create_table(
        "projects",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("owner_id", uuid, sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("description", sa.String(2000)),
        sa.Column("status", sa.String(16), server_default="active", nullable=False),
        sa.Column("archived_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.CheckConstraint("char_length(trim(name)) BETWEEN 1 AND 120", name="ck_projects_name"),
        sa.CheckConstraint("description IS NULL OR char_length(description) <= 2000", name="ck_projects_description"),
        sa.CheckConstraint("status IN ('active', 'archived')", name="ck_projects_status"),
    )
    op.create_index("ix_projects_owner_updated", "projects", ["owner_id", sa.text("updated_at DESC")])
    op.create_table(
        "datasets",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("slug", sa.String(120), nullable=False, unique=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("enabled", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
    )
    op.create_table(
        "dataset_revisions",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("dataset_id", uuid, sa.ForeignKey("datasets.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("source_revision", sa.String(255), nullable=False),
        sa.Column("registry_version", sa.String(64), nullable=False),
        sa.Column("source_uri", sa.Text(), nullable=False),
        sa.Column("license_notice", sa.Text(), nullable=False),
        sa.Column("checksums", jsonb, nullable=False),
        sa.Column("validation_report", jsonb),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.UniqueConstraint("dataset_id", "source_revision", "registry_version", name="uq_dataset_revision_source"),
    )
    op.create_table(
        "workflows",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("project_id", uuid, sa.ForeignKey("projects.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("objective", sa.Text(), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("idempotency_key", sa.String(255), nullable=False),
        sa.Column("request_hash", sa.String(71), nullable=False),
        sa.Column("contract_version", sa.String(32), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.CheckConstraint("status IN ('queued','planning','awaiting_approval','running','cancel_requested','succeeded','failed','cancelled')", name="ck_workflows_status"),
        sa.UniqueConstraint("project_id", "idempotency_key", name="uq_workflows_project_idempotency"),
    )
    op.create_index("ix_workflows_project_created", "workflows", ["project_id", sa.text("created_at DESC")])
    op.create_table(
        "workflow_steps",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("workflow_id", uuid, sa.ForeignKey("workflows.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("step_key", sa.String(120), nullable=False),
        sa.Column("ordinal", sa.Integer(), nullable=False),
        sa.Column("agent_role", sa.String(80), nullable=False),
        sa.Column("status", sa.String(24), nullable=False),
        sa.Column("input_json", jsonb, nullable=False),
        sa.Column("output_json", jsonb),
        sa.Column("started_at", sa.DateTime(timezone=True)),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.CheckConstraint("ordinal >= 0", name="ck_workflow_steps_ordinal"),
        sa.CheckConstraint("status IN ('pending','running','succeeded','failed','skipped','cancelled')", name="ck_workflow_steps_status"),
        sa.UniqueConstraint("workflow_id", "step_key", name="uq_workflow_steps_key"),
        sa.UniqueConstraint("workflow_id", "ordinal", name="uq_workflow_steps_ordinal"),
    )
    op.create_table(
        "workflow_events",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("workflow_id", uuid, sa.ForeignKey("workflows.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("step_id", uuid, sa.ForeignKey("workflow_steps.id", ondelete="RESTRICT")),
        sa.Column("sequence", sa.BigInteger(), nullable=False),
        sa.Column("event_type", sa.String(120), nullable=False),
        sa.Column("actor_type", sa.String(40), nullable=False),
        sa.Column("actor_id", sa.String(255)),
        sa.Column("payload_json", jsonb, nullable=False),
        sa.Column("schema_version", sa.String(32), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.CheckConstraint("sequence > 0", name="ck_workflow_events_sequence"),
        sa.UniqueConstraint("workflow_id", "sequence", name="uq_workflow_events_sequence"),
    )
    op.create_index("ix_workflow_events_workflow_sequence", "workflow_events", ["workflow_id", "sequence"])
    op.create_table(
        "approvals",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("workflow_id", uuid, sa.ForeignKey("workflows.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("action_type", sa.String(120), nullable=False),
        sa.Column("action_payload", jsonb, nullable=False),
        sa.Column("action_hash", sa.String(71), nullable=False),
        sa.Column("status", sa.String(24), nullable=False),
        sa.Column("requested_by_type", sa.String(40), nullable=False),
        sa.Column("requested_by_id", sa.String(255)),
        sa.Column("decided_by", uuid, sa.ForeignKey("users.id", ondelete="RESTRICT")),
        sa.Column("reason", sa.Text()),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("requested_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.Column("decided_at", sa.DateTime(timezone=True)),
        sa.CheckConstraint("status IN ('pending','approved','rejected','expired','cancelled','consumed')", name="ck_approvals_status"),
    )
    op.create_index("ix_approvals_pending_expiry", "approvals", ["expires_at"], postgresql_where=sa.text("status = 'pending'"))
    op.create_table(
        "experiments",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("project_id", uuid, sa.ForeignKey("projects.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("workflow_id", uuid, sa.ForeignKey("workflows.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("dataset_revision_id", uuid, sa.ForeignKey("dataset_revisions.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("model_family", sa.String(100), nullable=False),
        sa.Column("status", sa.String(24), nullable=False),
        sa.Column("seed", sa.Integer()),
        sa.Column("config_json", jsonb, nullable=False),
        sa.Column("run_spec_hash", sa.String(71)),
        sa.Column("code_revision", sa.String(80)),
        sa.Column("current_attempt_number", sa.Integer(), server_default="0", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.CheckConstraint("status IN ('queued','running','succeeded','failed','cancelled')", name="ck_experiments_status"),
        sa.CheckConstraint("seed IS NULL OR seed BETWEEN 0 AND 2147483647", name="ck_experiments_seed"),
    )
    op.create_index("ix_experiments_project_created", "experiments", ["project_id", sa.text("created_at DESC")])
    op.create_index("ix_experiments_workflow", "experiments", ["workflow_id"])
    op.create_table(
        "experiment_attempts",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("experiment_id", uuid, sa.ForeignKey("experiments.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("attempt_number", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(24), nullable=False),
        sa.Column("worker_ref", sa.String(255)),
        sa.Column("started_at", sa.DateTime(timezone=True)),
        sa.Column("heartbeat_at", sa.DateTime(timezone=True)),
        sa.Column("finished_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.Column("failure_code", sa.String(120)),
        sa.Column("failure_summary", sa.Text()),
        sa.CheckConstraint("attempt_number > 0", name="ck_attempts_number"),
        sa.CheckConstraint("status IN ('queued','running','cancel_requested','succeeded','failed','cancelled','interrupted')", name="ck_attempts_status"),
        sa.UniqueConstraint("experiment_id", "attempt_number", name="uq_attempts_experiment_number"),
    )
    op.create_table(
        "metrics",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("experiment_id", uuid, sa.ForeignKey("experiments.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("evaluation_revision", sa.Integer(), nullable=False),
        sa.Column("split", sa.String(16), nullable=False),
        sa.Column("metric_name", sa.String(120), nullable=False),
        sa.Column("class_label", sa.String(120)),
        sa.Column("metric_value", sa.Numeric(24, 12), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.CheckConstraint("evaluation_revision > 0", name="ck_metrics_revision"),
        sa.CheckConstraint("split IN ('validation','test')", name="ck_metrics_split"),
        sa.UniqueConstraint("experiment_id", "evaluation_revision", "split", "metric_name", "class_label", name="uq_metrics_evaluation_key"),
    )
    op.create_table(
        "artifacts",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("experiment_id", uuid, sa.ForeignKey("experiments.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("kind", sa.String(100), nullable=False),
        sa.Column("format", sa.String(80), nullable=False),
        sa.Column("storage_key", sa.String(1024), nullable=False, unique=True),
        sa.Column("sha256", sa.String(64), nullable=False),
        sa.Column("size_bytes", sa.BigInteger(), nullable=False),
        sa.Column("content_type", sa.String(255), nullable=False),
        sa.Column("metadata_json", jsonb, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.Column("retain_until", sa.DateTime(timezone=True)),
        sa.Column("pinned_by_owner", sa.Boolean(), server_default=sa.text("false"), nullable=False),
        sa.CheckConstraint("size_bytes >= 0", name="ck_artifacts_size"),
    )
    op.create_index("ix_artifacts_experiment_kind", "artifacts", ["experiment_id", "kind"])
    op.create_table(
        "agent_invocations",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("workflow_id", uuid, sa.ForeignKey("workflows.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("step_id", uuid, sa.ForeignKey("workflow_steps.id", ondelete="RESTRICT")),
        sa.Column("role", sa.String(80), nullable=False),
        sa.Column("provider", sa.String(80)),
        sa.Column("model", sa.String(120)),
        sa.Column("contract_version", sa.String(32), nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("usage_json", jsonb),
        sa.Column("latency_ms", sa.Integer()),
        sa.Column("error_code", sa.String(120)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
    )
    op.create_table(
        "usage_records",
        sa.Column("id", uuid, primary_key=True),
        sa.Column("workflow_id", uuid, sa.ForeignKey("workflows.id", ondelete="RESTRICT")),
        sa.Column("service", sa.String(120), nullable=False),
        sa.Column("provider", sa.String(80)),
        sa.Column("quantity", sa.Numeric(24, 12), nullable=False),
        sa.Column("unit", sa.String(80), nullable=False),
        sa.Column("estimated_cost", sa.Numeric(14, 4), server_default="0", nullable=False),
        sa.Column("currency", sa.String(3), server_default="INR", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=now, nullable=False),
        sa.CheckConstraint("estimated_cost >= 0", name="ck_usage_estimated_cost"),
    )


def downgrade() -> None:
    """Drop tables in reverse dependency order; this migration is reversible."""
    op.drop_table("usage_records")
    op.drop_table("agent_invocations")
    op.drop_index("ix_artifacts_experiment_kind", table_name="artifacts")
    op.drop_table("artifacts")
    op.drop_table("metrics")
    op.drop_table("experiment_attempts")
    op.drop_index("ix_experiments_workflow", table_name="experiments")
    op.drop_index("ix_experiments_project_created", table_name="experiments")
    op.drop_table("experiments")
    op.drop_index("ix_approvals_pending_expiry", table_name="approvals")
    op.drop_table("approvals")
    op.drop_index("ix_workflow_events_workflow_sequence", table_name="workflow_events")
    op.drop_table("workflow_events")
    op.drop_table("workflow_steps")
    op.drop_index("ix_workflows_project_created", table_name="workflows")
    op.drop_table("workflows")
    op.drop_table("dataset_revisions")
    op.drop_table("datasets")
    op.drop_index("ix_projects_owner_updated", table_name="projects")
    op.drop_table("projects")
    op.drop_table("users")
