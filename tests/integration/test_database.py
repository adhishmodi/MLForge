"""PostgreSQL migration and database connectivity tests."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from mlforge.main import create_app


def test_migrated_schema_contains_all_phase_four_tables() -> None:
    app = create_app()
    with TestClient(app) as client:
        assert client.get("/api/v1/readyz").status_code == 200
        factory = app.state.session_factory

        async def table_names() -> set[str]:
            async with factory() as session:
                result = await session.execute(
                    text(
                        "SELECT tablename FROM pg_tables "
                        "WHERE schemaname = 'public' AND tablename <> 'alembic_version'"
                    )
                )
                return set(result.scalars().all())

        import asyncio

        names = asyncio.run(table_names())

    expected = {
        "users", "projects", "datasets", "dataset_revisions", "workflows",
        "workflow_steps", "workflow_events", "approvals", "experiments",
        "experiment_attempts", "metrics", "artifacts", "agent_invocations",
        "usage_records",
    }
    assert expected.issubset(names)


def test_project_owner_foreign_key_is_enforced() -> None:
    app = create_app()
    with TestClient(app):
        factory = app.state.session_factory

        async def invalid_insert() -> None:
            async with factory() as session:
                await session.execute(
                    text(
                        "INSERT INTO projects (id, owner_id, name) "
                        "VALUES (gen_random_uuid(), gen_random_uuid(), 'orphan')"
                    )
                )
                await session.commit()

        import asyncio
        from sqlalchemy.exc import IntegrityError

        with pytest.raises(IntegrityError):
            asyncio.run(invalid_insert())
