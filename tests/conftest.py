from collections.abc import AsyncIterator
from unittest.mock import AsyncMock

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.dependencies import get_conn, get_gemini, get_groq
from app.main import app


def make_gemini_mock() -> AsyncMock:
    gemini = AsyncMock()
    gemini.models.embed_content.return_value = AsyncMock(
        embeddings=[AsyncMock(values=[0.1, 0.2, 0.3])]
    )
    return gemini


def make_groq_mock() -> AsyncMock:
    groq = AsyncMock()
    groq.chat.completions.create.return_value = AsyncMock(
        choices=[AsyncMock(message=AsyncMock(content="Test answer."))]
    )
    return groq


def make_conn_mock(rows: list[dict] | None = None) -> AsyncMock:
    conn = AsyncMock()
    cursor = AsyncMock()
    cursor.fetchall.return_value = rows or []
    conn.execute.return_value = cursor
    return conn


def override_get_conn(rows: list[dict] | None = None):
    async def _get_conn() -> AsyncIterator[AsyncMock]:
        yield make_conn_mock(rows)

    return _get_conn


@pytest.fixture
def client():
    app.dependency_overrides[get_gemini] = make_gemini_mock
    app.dependency_overrides[get_groq] = make_groq_mock
    app.dependency_overrides[get_conn] = override_get_conn()
    try:
        yield AsyncClient(transport=ASGITransport(app=app), base_url="http://test")
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def client_with_rows():
    rows = [{"content": "Some context.", "source": "doc.pdf", "similarity": 0.95}]
    app.dependency_overrides[get_gemini] = make_gemini_mock
    app.dependency_overrides[get_groq] = make_groq_mock
    app.dependency_overrides[get_conn] = override_get_conn(rows)
    try:
        yield AsyncClient(transport=ASGITransport(app=app), base_url="http://test")
    finally:
        app.dependency_overrides.clear()
