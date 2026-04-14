from dataclasses import dataclass, field
from typing import Any

from app.domain.enums import ContextStatus, RagDecision, ResponseType


@dataclass(slots=True)
class RetrievedChunk:
    chunk_id: str
    document_id: str
    text: str
    score: float
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class DocumentChunk:
    chunk_id: str
    document_id: str
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class RetrievedContext:
    query_used: str
    chunks: list[RetrievedChunk] = field(default_factory=list)


@dataclass(slots=True)
class IngestionResult:
    namespace: str
    ingested_documents: int
    created_chunks: int


@dataclass(slots=True)
class AgentPlan:
    decision: RagDecision
    rewritten_query: str | None = None
    should_retry: bool = False


@dataclass(slots=True)
class AnswerResult:
    answer: str
    decision: RagDecision
    context_status: ContextStatus
    response_type: ResponseType
    rewritten_query: str | None = None
    sources: list[RetrievedChunk] = field(default_factory=list)


@dataclass(slots=True)
class EvaluationResult:
    case_id: str
    relevance_score: float
    groundedness_score: float
    had_enough_context: bool
    passed: bool
    notes: str | None = None
