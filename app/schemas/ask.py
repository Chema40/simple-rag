from pydantic import BaseModel, Field

from app.schemas.documents import SourceItem


class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    namespace: str = Field(default="default", min_length=1)
    top_k: int = Field(default=4, ge=1, le=20)
    conversation_id: str | None = Field(default=None)


class AskResponse(BaseModel):
    answer: str = Field(min_length=1)
    used_rag: bool
    context_sufficient: bool
    rewritten_query: str | None = Field(default=None)
    sources: list[SourceItem] = Field(default_factory=list)
