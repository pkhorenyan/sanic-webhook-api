
from alembic import context
from sqlalchemy.ext.asyncio import create_async_engine, AsyncConnection
from app.models import Base
from app.config import DB_URL
import asyncio

config = context.config
config.set_main_option("sqlalchemy.url", DB_URL)
connectable = create_async_engine(config.get_main_option("sqlalchemy.url"), echo=True)

async def run_migrations_online():
    async with connectable.connect() as connection:
        await connection.run_sync(
            lambda sync_conn: context.configure(
                connection=sync_conn,
                target_metadata=Base.metadata,
                include_schemas=True,
                include_name=lambda name, type_, parent_names: name in ['public']
            )
        )
        async with connection.begin():  # Начинаем транзакцию
            await connection.run_sync(lambda sync_conn: context.run_migrations())
        # Транзакция автоматически фиксируется при выходе из контекста

if context.is_offline_mode():
    raise Exception("Offline mode not supported")
else:
    asyncio.run(run_migrations_online())