from google.genai.client import AsyncClient
from groq import AsyncGroq
from psycopg_pool import AsyncConnectionPool
from starlette.datastructures import State


class AppState(State):
    gemini: AsyncClient
    groq: AsyncGroq
    pool: AsyncConnectionPool
