from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_name: str = Field(default="PT AI Engineer API", alias="APP_NAME")
    app_env: str = Field(default="dev", alias="APP_ENV")
    app_host: str = Field(default="0.0.0.0", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")
    app_log_level: str = Field(default="INFO", alias="APP_LOG_LEVEL")

    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4o-mini", alias="OPENAI_MODEL")
    embedding_model: str = Field(
        default="text-embedding-3-small", alias="EMBEDDING_MODEL"
    )

    vector_store_dir: Path = Field(
        default=Path("data/vector_store"), alias="VECTOR_STORE_DIR"
    )
    vector_store_collection: str = Field(
        default="pt_ai_engineer", alias="VECTOR_STORE_COLLECTION"
    )
    raw_data_dir: Path = Field(default=Path("data/raw"), alias="RAW_DATA_DIR")
    processed_data_dir: Path = Field(
        default=Path("data/processed"), alias="PROCESSED_DATA_DIR"
    )
    eval_data_dir: Path = Field(default=Path("data/eval"), alias="EVAL_DATA_DIR")
    chunk_size: int = Field(default=800, alias="CHUNK_SIZE")
    chunk_overlap: int = Field(default=120, alias="CHUNK_OVERLAP")
    retrieval_top_k: int = Field(default=4, alias="RETRIEVAL_TOP_K")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Devuelve la configuración de la aplicación cacheada."""
    return Settings()
