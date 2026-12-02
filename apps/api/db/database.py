
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from db.base import Base as Base
from settings.settings import AppConfig

engine = create_async_engine(AppConfig.DATABASE_URL, echo=True)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db():
    async with SessionLocal() as session:
        yield session
