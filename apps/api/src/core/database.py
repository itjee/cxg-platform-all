from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlmodel import SQLModel
from typing import AsyncGenerator
import asyncpg

from src.core.config import settings

class Base(DeclarativeBase):
    pass

class DatabaseManager:
    def __init__(self, database_url: str):
        # PostgreSQL URL을 asyncpg용으로 변경
        async_url = database_url.replace(
            "postgresql://", "postgresql+asyncpg://"
        )
        
        self.async_engine = create_async_engine(
            async_url,
            echo=settings.DEBUG,
            future=True,
            pool_size=10,
            max_overflow=20,
        )
        
        self.async_session = async_sessionmaker(
            bind=self.async_engine,
            class_=AsyncSession,
            expire_on_commit=False
        )

    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        async with self.async_session() as session:
            try:
                yield session
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()

    async def create_tables(self):
        async with self.async_engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.create_all)

    async def close(self):
        await self.async_engine.dispose()

# 전역 데이터베이스 매니저
db_manager = DatabaseManager(settings.DATABASE_URL)

# 의존성 주입용 함수
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async for session in db_manager.get_session():
        yield session