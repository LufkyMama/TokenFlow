"""Database connectivity only: engine factory and a readiness probe.

No business models or tables live here.
"""

import asyncio
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine


def ensure_sqlite_parent_dir(database_url: str) -> None:
    """Create the parent directory of a file-based SQLite database if missing."""
    url = make_url(database_url)
    if url.get_backend_name() == "sqlite" and url.database and url.database != ":memory:":
        Path(url.database).parent.mkdir(parents=True, exist_ok=True)


def create_engine(database_url: str) -> AsyncEngine:
    """Build an async engine. Does not open a connection."""
    ensure_sqlite_parent_dir(database_url)
    return create_async_engine(database_url, pool_pre_ping=True)


async def check_database(engine: AsyncEngine, timeout_seconds: float) -> bool:
    """Return True if ``SELECT 1`` succeeds within the timeout, else False."""
    try:
        async with asyncio.timeout(timeout_seconds):
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
    except Exception:
        return False
    return True
