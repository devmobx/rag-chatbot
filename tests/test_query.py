from unittest.mock import patch

from app.core.exceptions import EmbeddingQuotaError, LLMQuotaError


async def test_query_returns_answer(client_with_rows):
    async with client_with_rows as c:
        response = await c.post("/query", json={"question": "What is this?"})

    assert response.status_code == 200
    data = response.json()
    assert data["answer"] == "Test answer."
    assert data["sources"] == ["doc.pdf"]
    assert data["top_similarity"] == 0.95


async def test_query_no_documents(client):
    async with client as c:
        response = await c.post("/query", json={"question": "What is this?"})

    assert response.status_code == 200
    assert response.json()["answer"] == "No relevant documents found."


async def test_query_missing_question(client):
    async with client as c:
        response = await c.post("/query", json={})

    assert response.status_code == 422


async def test_query_embedding_quota_returns_429(client):
    with patch(
        "app.query.service.embed_text",
        side_effect=EmbeddingQuotaError("Quota exceeded"),
    ):
        async with client as c:
            response = await c.post("/query", json={"question": "What is this?"})

    assert response.status_code == 429
    assert "detail" in response.json()


async def test_query_llm_quota_returns_429(client_with_rows):
    with patch(
        "app.query.service.generate_answer",
        side_effect=LLMQuotaError("Quota exceeded"),
    ):
        async with client_with_rows as c:
            response = await c.post("/query", json={"question": "What is this?"})

    assert response.status_code == 429
    assert "detail" in response.json()
