from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

# SQLite database location
DATABASE_URL = "sqlite+aiosqlite:///./backend/careermatch.db"

# Create database engine
engine = create_async_engine(DATABASE_URL, echo=True)

# Create database session
SessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False
)

# Base class for database models
class Base(DeclarativeBase):
    pass

async def get_db():
    async with SessionLocal() as session:
        yield session