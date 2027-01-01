import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from google.genai import Client, types
from psycopg import sql
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

from app.config import DEFAULT_EMBEDDING_MODEL, EMBEDDING_MODELS_CONFIG

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):

    app.state.embedding_model = os.getenv("EMBEDDING_MODEL", DEFAULT_EMBEDDING_MODEL)

    async with Client(http_options=types.HttpOptions(api_version="v1")).aio as gemini:
        app.state.gemini = gemini

        async with AsyncConnectionPool(
            str(os.getenv("DATABASE_URL")),
            min_size=int(os.getenv("DATABASE_POOL_MIN", "2")),
            max_size=int(os.getenv("DATABASE_POOL_MAX", "10")),
            timeout=5,
            kwargs={"row_factory": dict_row},
            check=AsyncConnectionPool.check_connection,
        ) as pool:
            app.state.pool = pool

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
                """).format(
                        dim=sql.Literal(
                            EMBEDDING_MODELS_CONFIG[
                                app.state.embedding_model
                            ].output_dimension
                        )
                    )
                )

            yield


app = FastAPI(title="rag-chatbot-api", lifespan=lifespan)
