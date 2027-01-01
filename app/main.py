import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from psycopg import sql
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    with ConnectionPool(
        str(os.getenv("DATABASE_URL")),
        min_size=int(os.getenv("DB_POOL_MIN", "2")),
        max_size=int(os.getenv("DB_POOL_MAX", "10")),
        timeout=5,
        kwargs={"row_factory": dict_row},
        check=ConnectionPool.check_connection,
    ) as pool:
        app.state.pool = pool

        with pool.connection() as conn:
            conn.execute("CREATE EXTENSION IF NOT EXISTS vector")

            conn.execute(
                sql.SQL("""
                CREATE TABLE IF NOT EXISTS documents(
                    id UUID PRIMARY KEY,
                    content TEXT NOT NULL,
                    source TEXT NOT NULL,
                    embedding VECTOR({dim})
                )
            """).format(
                    dim=sql.Literal(int(os.getenv("MODEL_OUTPUT_DIMENSION_SIZE", 3072)))
                )
            )

        yield


app = FastAPI(title="rag-chatbot-api", lifespan=lifespan)
