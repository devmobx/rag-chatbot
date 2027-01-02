from dataclasses import dataclass
from pathlib import Path

from google.genai.client import AsyncClient
from groq import AsyncGroq
from psycopg_pool import AsyncConnectionPool
from pydantic import field_validator
from pydantic_settings import BaseSettings
from starlette.datastructures import State


class AppState(State):
    gemini: AsyncClient
    groq: AsyncGroq
    pool: AsyncConnectionPool


@dataclass(frozen=True)
class EmbeddingModelConfig:
    output_dimension: int


EMBEDDING_MODELS_CONFIG = {
    "gemini-embedding-2": EmbeddingModelConfig(output_dimension=3072),
    "gemini-embedding-001": EmbeddingModelConfig(output_dimension=3072),
}


class Settings(BaseSettings):
    gemini_api_key: str
    embedding_model: str
    groq_api_key: str
    large_language_model: str
    postgres_user: str
    postgres_password: str
    postgres_db: str
    database_url: str
    database_pool_min: int = 2
    database_pool_max: int = 10
    port: int = 3000

    model_config = {"env_file": Path(__file__).parents[2] / ".env"}

    @field_validator("embedding_model")
    @classmethod
    def validate_embedding_model(cls, v: str) -> str:
        if v not in EMBEDDING_MODELS_CONFIG:
            raise ValueError(
                f"Unknown embedding model: {v}. Valid models: {
                    list(EMBEDDING_MODELS_CONFIG.keys())
                }"
            )
        return v

    @property
    def embedding_dimensions(self) -> int:
        return EMBEDDING_MODELS_CONFIG[self.embedding_model].output_dimension


settings = Settings()  # type: ignore
