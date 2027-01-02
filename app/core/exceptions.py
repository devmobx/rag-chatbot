import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


class EmbeddingError(Exception):
    pass


class EmbeddingQuotaError(EmbeddingError):
    pass


class LLMError(Exception):
    pass


class LLMQuotaError(LLMError):
    pass


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(EmbeddingQuotaError)
    async def embedding_quota_handler(
        request: Request, exc: EmbeddingQuotaError
    ) -> JSONResponse:
        logger.exception(exc)
        return JSONResponse(status_code=429, content={"detail": str(exc)})

    @app.exception_handler(EmbeddingError)
    async def embedding_error_handler(
        request: Request, exc: EmbeddingError
    ) -> JSONResponse:
        logger.exception(exc)
        return JSONResponse(
            status_code=502, content={"detail": "Embedding service unavailable."}
        )

    @app.exception_handler(LLMQuotaError)
    async def llm_quota_handler(request: Request, exc: LLMQuotaError) -> JSONResponse:
        logger.exception(exc)
        return JSONResponse(status_code=429, content={"detail": str(exc)})

    @app.exception_handler(LLMError)
    async def llm_error_handler(request: Request, exc: LLMError) -> JSONResponse:
        logger.exception(exc)
        return JSONResponse(
            status_code=502, content={"detail": "LLM service unavailable."}
        )
