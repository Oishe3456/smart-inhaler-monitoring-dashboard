"""Engine and session management."""

from collections.abc import AsyncIterator

from fastapi import Request
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# Longest wait for a free connection, for a new one, and for one statement. The API has to answer
# before the dashboard gives up (10 seconds), or the dashboard would blame the API.
TIMEOUT_S = 5.0


class Database:
    def __init__(self, url: str, *, command_timeout_s: float = TIMEOUT_S) -> None:
        self._engine = create_async_engine(
            url,
            pool_pre_ping=True,
            pool_timeout=TIMEOUT_S,
            hide_parameters=True,
            connect_args={"timeout": TIMEOUT_S, "command_timeout": command_timeout_s},
        )
        self.session_factory = async_sessionmaker(self._engine, expire_on_commit=False)

    async def is_available(self) -> bool:
        try:
            async with self._engine.connect() as connection:
                await connection.execute(text("SELECT 1"))
        except Exception:  # any failure to answer means "not available"
            return False
        return True

    async def dispose(self) -> None:
        await self._engine.dispose()


async def get_session(request: Request) -> AsyncIterator[AsyncSession]:
    database: Database = request.app.state.database
    async with database.session_factory() as session:
        yield session
