from google.genai.client import AsyncClient
from groq import AsyncGroq
from psycopg import AsyncConnection
from psycopg.rows import DictRow

from app.core.embeddings import embed_text, generate_answer


async def query_document(
    gemini: AsyncClient, groq: AsyncGroq, conn: AsyncConnection[DictRow], question: str
):
    question_embedding = await embed_text(gemini, question)
    cursor = await conn.execute(
        """
        SELECT content, source,
                1 - (embedding <=> %s::vector) AS similarity
        FROM documents
        ORDER BY embedding <=> %s::vector
        LIMIT 5
        """,
        (str(question_embedding), str(question_embedding)),
    )

    rows = await cursor.fetchall()

    if len(rows) == 0:
        return {"answer": "No relevant documents found.", "sources": []}

    context = "\n\n---\n\n".join([r["content"] for r in rows])
    answer = await generate_answer(groq, context, question)

    return {
        "answer": answer,
        "sources": list(set(r["source"] for r in rows)),
        "top_similarity": round(float(rows[0]["similarity"]), 3),
    }
