from google.genai.client import AsyncClient
from groq import AsyncGroq

from app.core.config import settings


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end].strip())
        start += chunk_size - overlap

    return [chunk for chunk in chunks if len(chunk) > 50]


async def embed_text(gemini: AsyncClient, text: str) -> list[float]:
    response = await gemini.models.embed_content(
        model=settings.embedding_model, contents=text
    )
    if not response.embeddings:
        raise ValueError("No embeddings returned from Gemini")

    return response.embeddings[0].values or []


async def generate_answer(groq: AsyncGroq, context: str, question: str):
    completion = await groq.chat.completions.create(
        model=settings.large_language_model,
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant. Answer the question using only the context provided. If the context does not contain enough information, say so clearly.",  # noqa: E501
            },
            {
                "role": "user",
                "content": f"Context:\n${context}\n\nQuestion: ${question}",
            },
        ],
    )

    return completion.choices[0].message.content
