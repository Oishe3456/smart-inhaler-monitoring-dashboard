import pytest
from sqlalchemy import text

from app.core.database import Database


async def test_a_query_that_never_answers_is_given_up(database_url: str) -> None:
    """Without a limit a stalled database would hang every request instead of returning 503."""
    database = Database(database_url, command_timeout_s=0.2)
    try:
        async with database.session_factory() as session:
            with pytest.raises(TimeoutError):
                await session.execute(text("SELECT pg_sleep(5)"))
    finally:
        await database.dispose()
