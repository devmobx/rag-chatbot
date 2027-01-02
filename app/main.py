from contextlib import asynccontextmanager

from fastapi import FastAPI
from google.genai import Client, types
from groq import AsyncGroq

from app.core.config import settings
from app.core.database import create_pool, init_db
from app.core.state import AppState


@asynccontextmanager
async def lifespan(app: FastAPI):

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
