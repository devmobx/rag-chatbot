from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from google.genai import Client, types
from groq import AsyncGroq

from app.core.config import AppState, settings
from app.core.database import create_pool, init_db
from app.core.exceptions import register_exception_handlers
from app.health.router import router as health_router
from app.ingest.router import router as ingest_router
from app.query.router import router as query_router

STATIC_DIR = Path(__file__).parent.parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:

    async with Client(
        api_key=settings.gemini_api_key,
        http_options=types.HttpOptions(api_version="v1"),
    ).aio as gemini:
        app.state.gemini = gemini

        async with AsyncGroq(api_key=settings.groq_api_key) as groq:
            app.state.groq = groq

            async with create_pool() as pool:
                app.state.pool = pool
                await init_db(pool)
                yield


app = FastAPI(title="RAG Chatbot API", lifespan=lifespan)
app.state = AppState()

register_exception_handlers(app)

app.include_router(health_router)
app.include_router(ingest_router)
app.include_router(query_router)

app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
