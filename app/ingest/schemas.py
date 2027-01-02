from pydantic import BaseModel


class IngestResponse(BaseModel):
    chunks_inserted: int
