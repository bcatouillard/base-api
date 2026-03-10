"""Postgresql DB engine."""

from typing import Annotated

from fastapi import Depends
from loguru import logger
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from src.shared.settings import Settings
from src.shared.utils.singleton import SingletonMeta


class AsyncDbEngine(metaclass=SingletonMeta):
    """Async Database Engine."""

    _engine: AsyncEngine
    _sessionfactory: async_sessionmaker[AsyncSession]

    def __init__(self, settings: Settings) -> None:
        """Represents Database.

        Args:
            settings (Settings): settings to be injected
        """
        self._engine = create_async_engine(
            url=settings.db_uri.unicode_string(),  # type: ignore[attr-defined]
        )
        self._sessionfactory = async_sessionmaker(
            bind=self._engine,
            expire_on_commit=False,
        )

    @staticmethod
    async def get_database_session(settings: Settings):
        """Create Database async session.

        Yields:
            AsyncSession: Database async session
        """
        async with AsyncDbEngine(settings)._sessionfactory() as session:
            try:
                yield session
            except Exception as e:
                logger.warning(f"Failed to create database session: {e}")
                raise
            finally:
                await session.close()


Db = Annotated[AsyncSession, Depends(AsyncDbEngine.get_database_session)]
