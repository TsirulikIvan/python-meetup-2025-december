from contextlib import asynccontextmanager
from typing import AsyncIterator

from that_depends import BaseContainer, providers
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from python_meetup_application_profiling.services.health_service import HealthService
from python_meetup_application_profiling.services.profiling_service import ProfilingService
from python_meetup_application_profiling.services.translation_service import TranslationService
from python_meetup_application_profiling.settings import settings


@asynccontextmanager
async def session_scope(session_maker: async_sessionmaker[AsyncSession]):
    session = session_maker()
    try:
        yield session
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()

def create_engine() -> AsyncEngine:
    return create_async_engine(settings.database_url, echo=False, pool_pre_ping=True)


def create_session_maker(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(bind=engine, expire_on_commit=False)


async def create_session(session_maker) -> AsyncIterator:
    async with session_scope(session_maker) as s:
        yield s


class IOCContainer(BaseContainer):
    engine = providers.Singleton(create_engine)
    session_maker = providers.Singleton(create_session_maker, engine)
    session = providers.Resource(create_session, session_maker)
    health_service = providers.Singleton(HealthService)
    profiling_service = providers.Singleton(ProfilingService)
    translation_service = providers.Singleton(TranslationService)
