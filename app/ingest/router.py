from fastapi import APIRouter, HTTPException, UploadFile

from app.core.dependencies import ConnDep, GeminiDep
from app.ingest.schemas import IngestResponse
from app.ingest.service import ingest_document

router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("", status_code=201)
async def ingest(
    file: UploadFile,
    gemini: GeminiDep,
    conn: ConnDep,
) -> IngestResponse:
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=415, detail="Only PDF files are supported")

    content = await file.read()
    chunks = await ingest_document(gemini, conn, content, file.filename or "unknown")

    return IngestResponse(chunks_inserted=chunks)
