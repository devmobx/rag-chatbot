from unittest.mock import AsyncMock, patch

from app.core.exceptions import EmbeddingQuotaError


async def test_ingest_success(client):
    with patch("app.ingest.router.ingest_document", new=AsyncMock(return_value=5)):
        async with client as c:
            response = await c.post(
                "/ingest",
                files={"file": ("test.pdf", b"pdf content", "application/pdf")},
            )
    assert response.status_code == 201
    assert response.json() == {"chunks_inserted": 5}


async def test_ingest_rejects_non_pdf(client):
    async with client as c:
        response = await c.post(
            "/ingest",
            files={"file": ("test.txt", b"hello", "text/plain")},
        )
    assert response.status_code == 415


async def test_ingest_embedding_quota_returns_429(client):
    with patch(
        "app.ingest.router.ingest_document",
        new=AsyncMock(side_effect=EmbeddingQuotaError("Quota exceeded")),
    ):
        async with client as c:
            response = await c.post(
                "/ingest",
                files={"file": ("test.pdf", b"pdf content", "application/pdf")},
            )
    assert response.status_code == 429
    assert "detail" in response.json()
