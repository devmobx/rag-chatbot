from fastapi import APIRouter

from app.core.dependencies import ConnDep, GeminiDep, GroqDep
from app.query.schemas import QueryRequest, QueryResponse
from app.query.service import query_document

router = APIRouter(prefix="/query", tags=["query"])


@router.post("", response_model=QueryResponse)
async def query(
    body: QueryRequest,
    gemini: GeminiDep,
    groq: GroqDep,
    conn: ConnDep,
) -> QueryResponse:
    result = await query_document(gemini, groq, conn, body.question)
    return QueryResponse(**result)
