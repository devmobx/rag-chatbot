import io
import uuid

from google.genai.client import AsyncClient
from psycopg import AsyncConnection
from psycopg.rows import DictRow
from pypdf import PdfReader

from app.core.embeddings import chunk_text, embed_text


async def ingest_document(
    gemini: AsyncClient,
    conn: AsyncConnection[DictRow],
    content: bytes,
    filename: str,
) -> int:

    reader = PdfReader(io.BytesIO(content))
    text = "".join(page.extract_text() or "" for page in reader.pages)

    chunks = chunk_text(text)

    for chunk in chunks:
        embedding = await embed_text(gemini, chunk)
        await conn.execute(
            """
            INSERT INTO documents (id, content, source, embedding)
            VALUES (%s, %s, %s, %s::vector)
            """,
            (str(uuid.uuid4()), chunk, filename, str(embedding)),
        )

    return len(chunks)
