from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv(verbose=True)

# Get DATABASE_URL_LOCAL if exists, otherwise DATABASE_URL
DB_URL = os.getenv("DATABASE_URL_LOCAL") or os.getenv("DATABASE_URL")

# Create async engine
engine = create_async_engine(
    DB_URL,
    echo=True,
    future=True
)

# Create async session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False
)


# Dependency injection için async generator
async def get_db():
    """
    FastAPI endpoint'lerinde kullanılacak DB session
    Kullanım: db: AsyncSession = Depends(get_db)
    """
    async with AsyncSessionLocal() as session:
        yield session



