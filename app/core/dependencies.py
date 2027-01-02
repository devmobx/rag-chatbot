from collections.abc import AsyncIterator
from typing import Annotated, cast

from fastapi import Depends, Request
from google.genai.client import AsyncClient
from groq import AsyncGroq
from psycopg import AsyncConnection
from psycopg.rows import DictRow

from app.core.config import AppState


def _state(request: Request) -> AppState:
    return request.app.state


async def get_gemini(request: Request) -> AsyncClient:
    return _state(request).gemini


async def get_groq(request: Request) -> AsyncGroq:
    return _state(request).groq


async def get_conn(request: Request) -> AsyncIterator[AsyncConnection[DictRow]]:
    async with _state(request).pool.connection() as conn:
        yield cast(AsyncConnection[DictRow], conn)


GeminiDep = Annotated[AsyncClient, Depends(get_gemini)]
GroqDep = Annotated[AsyncGroq, Depends(get_groq)]
ConnDep = Annotated[AsyncConnection[DictRow], Depends(get_conn)]
