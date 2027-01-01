from dataclasses import dataclass

DEFAULT_EMBEDDING_MODEL = "gemini-embedding-2"


@dataclass(frozen=True)
class EmbeddingModelConfig:
    output_dimension: int


EMBEDDING_MODELS_CONFIG = {
    DEFAULT_EMBEDDING_MODEL: EmbeddingModelConfig(output_dimension=3072),
    "gemini-embedding-001": EmbeddingModelConfig(output_dimension=3072),
}
