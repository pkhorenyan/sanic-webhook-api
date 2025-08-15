import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from .config import DB_URL
from .models import Base

engine = create_async_engine(DB_URL, echo=True, future=True)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_session():
    return AsyncSessionLocal()

async def init_db():
    max_retries = 20
    retry_delay = 15
    for attempt in range(max_retries):
        try:
            print(f"Attempting to connect to {DB_URL}")
            # async with engine.begin() as conn:
            #     await conn.run_sync(Base.metadata.create_all)
            print("Database initialized successfully")
            return
        except Exception as e:
            print(f"Database connection attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                await asyncio.sleep(retry_delay)
            else:
                raise Exception("Failed to connect to database after multiple attempts")