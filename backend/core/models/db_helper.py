from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from core.config import settings


class DBHelper:
    def __init__(self, url: str, echo: bool):
        self.engine: AsyncEngine = create_async_engine(
            url=url,
            echo=echo,
        )

        self.sessionmaker = async_sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            autoflush=False,
            autocommit=False,
            expire_on_commit=False,
        )

    async def dispose(self) -> None:
        await self.engine.dispose()

    async def session_getter(self) -> AsyncGenerator[AsyncSession, None]:
        async with self.sessionmaker() as session:
            yield session


db_helper = DBHelper(
    url=settings.db.url,
    echo=settings.db.echo,
)