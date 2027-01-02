from google.genai.client import AsyncClient
from google.genai.errors import ClientError
from groq import APIStatusError, AsyncGroq

from app.core.config import settings
from app.core.exceptions import (
    EmbeddingError,
    EmbeddingQuotaError,
    LLMError,
    LLMQuotaError,
)


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end].strip())
        start += chunk_size - overlap

    return [chunk for chunk in chunks if len(chunk) > 50]


async def embed_text(gemini: AsyncClient, text: str) -> list[float]:
    try:
        response = await gemini.models.embed_content(
            model=settings.embedding_model, contents=text
        )
    except ClientError as e:
        if e.code == 429:
            raise EmbeddingQuotaError(
                "Embedding quota exceeded. Try again later."
            ) from e
        raise EmbeddingError("Embedding service failed.") from e

    if not response.embeddings:
        raise EmbeddingError("No embeddings returned.")

    return response.embeddings[0].values or []


async def embed_texts(gemini: AsyncClient, texts: list[str]) -> list[list[float]]:
    try:
        response = await gemini.models.embed_content(
            model=settings.embedding_model, contents=texts
        )
    except ClientError as e:
        if e.code == 429:
            raise EmbeddingQuotaError(
                "Embedding quota exceeded. Try again later."
            ) from e
        raise EmbeddingError("Embedding service failed.") from e

    if not response.embeddings:
        raise EmbeddingError("No embeddings returned.")

    return [emb.values or [] for emb in response.embeddings]


async def generate_answer(groq: AsyncGroq, context: str, question: str) -> str:
    try:
        completion = await groq.chat.completions.create(
            model=settings.large_language_model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful assistant. Answer the question using only the context provided. If the context does not contain enough information, say so clearly.",
                },
                {
                    "role": "user",
                    "content": f"Context:\n{context}\n\nQuestion: {question}",
                },
            ],
        )
    except APIStatusError as e:
        if e.status_code == 429:
            raise LLMQuotaError("LLM quota exceeded. Try again later.") from e
        raise LLMError("LLM service failed.") from e

    return completion.choices[0].message.content or ""
