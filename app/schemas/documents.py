from typing import Any

from pydantic import BaseModel, Field


class DocumentItem(BaseModel):
    id: str | None = Field(default=None, description="Optional external document identifier.")
    text: str = Field(min_length=1, description="Document raw text.")
    source: str | None = Field(
        default=None, description="Optional source name, path, or URL."
    )
    metadata: dict[str, Any] = Field(default_factory=dict)


class ChunkItem(BaseModel):
    chunk_id: str = Field(min_length=1)
    document_id: str = Field(min_length=1)
    text: str = Field(min_length=1)
    metadata: dict[str, Any] = Field(default_factory=dict)


class SourceItem(BaseModel):
    chunk_id: str = Field(min_length=1)
    document_id: str = Field(min_length=1)
    text: str = Field(min_length=1)
    score: float = Field(ge=0.0, le=1.0)
    metadata: dict[str, Any] = Field(default_factory=dict)
