from pydantic import BaseModel, Field

from app.schemas.documents import DocumentItem


class IngestRequest(BaseModel):
    documents: list[DocumentItem] = Field(min_length=1)
    namespace: str = Field(default="default", min_length=1)


class IngestResponse(BaseModel):
    status: str = Field(default="ok")
    namespace: str = Field(min_length=1)
    ingested_documents: int = Field(ge=0)
    created_chunks: int = Field(ge=0)
