from psycopg import sql
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

from app.core.config import settings


def create_pool() -> AsyncConnectionPool:
    return AsyncConnectionPool(
        settings.database_url,
        min_size=settings.database_pool_min,
        max_size=settings.database_pool_max,
        timeout=5,
        kwargs={"row_factory": dict_row},
        check=AsyncConnectionPool.check_connection,
    )


async def init_db(pool: AsyncConnectionPool) -> None:
    async with pool.connection() as conn:
        await conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        await conn.execute(
            sql.SQL("""
                CREATE TABLE IF NOT EXISTS documents(
                    id UUID PRIMARY KEY,
                    content TEXT NOT NULL,
                    source TEXT NOT NULL,
                    embedding VECTOR({dim})
                )
            """).format(dim=sql.Literal(settings.embedding_dimensions))
        )
