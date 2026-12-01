"""PostgreSQL migration and database constraint tests."""

import asyncio
from uuid import uuid4

import pytest
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import create_async_engine

from mlforge.config import get_settings


def test_migrated_schema_contains_all_phase_four_tables() -> None:
    database_url = get_settings().database_url
    assert database_url is not None
    engine = create_async_engine(database_url)

    async def inspect_schema() -> set[str]:
        try:
            async with engine.connect() as connection:
                return await connection.run_sync(
                    lambda sync_connection: set(inspect(sync_connection).get_table_names())
                )
        finally:
            await engine.dispose()

    names = asyncio.run(inspect_schema())

    expected = {
        "users",
        "projects",
        "datasets",
        "dataset_revisions",
        "workflows",
        "workflow_steps",
        "workflow_events",
        "approvals",
        "experiments",
        "experiment_attempts",
        "metrics",
        "artifacts",
        "agent_invocations",
        "usage_records",
    }
    assert expected.issubset(names)


def test_project_owner_foreign_key_is_enforced() -> None:
    database_url = get_settings().database_url
    assert database_url is not None
    engine = create_async_engine(database_url)

    async def invalid_insert() -> None:
        try:
            async with engine.begin() as connection:
                await connection.execute(
                    text(
                        "INSERT INTO projects (id, owner_id, name) "
                        "VALUES (:project_id, :owner_id, 'orphan')"
                    ),
                    {"project_id": uuid4(), "owner_id": uuid4()},
                )
        finally:
            await engine.dispose()

    with pytest.raises(IntegrityError):
        asyncio.run(invalid_insert())
