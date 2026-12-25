"""The migration history must build, unbuild and match the models."""

import re

from alembic import command
from sqlalchemy import Enum, text
from sqlalchemy.ext.asyncio import AsyncConnection

from app.models import Base
from tests.conftest import alembic_config


def test_downgrade_then_upgrade(migrated_database: str) -> None:
    config = alembic_config(migrated_database)
    command.downgrade(config, "base")
    command.upgrade(config, "head")


def test_models_match_the_migrations(migrated_database: str) -> None:
    command.check(alembic_config(migrated_database))


async def test_the_database_allows_exactly_the_values_of_each_enum(
    connection: AsyncConnection,
) -> None:
    """`alembic check` does not compare CHECK constraints, so a new value could be forgotten."""
    query = "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint WHERE contype = 'c'"
    definitions = {name: definition for name, definition in await connection.execute(text(query))}
    columns = [
        (table.name, column.type)
        for table in Base.metadata.tables.values()
        for column in table.columns
        if isinstance(column.type, Enum)
    ]
    assert columns
    for table_name, enum in columns:
        name = f"ck_{table_name}_{enum.name}"
        allowed = set(re.findall(r"'([^']+)'", definitions[name]))
        assert allowed == set(enum.enums), name
