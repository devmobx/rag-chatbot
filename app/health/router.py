from fastapi import APIRouter

from app.core.dependencies import ConnDep
from app.health.schemas import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health(conn: ConnDep) -> HealthResponse:
    await conn.execute("SELECT 1")
    return HealthResponse(status="ok", database="ok")
