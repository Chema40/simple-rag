from enum import StrEnum


class RagDecision(StrEnum):
    USE_RAG = "use_rag"
    DIRECT_ANSWER = "direct_answer"


class ContextStatus(StrEnum):
    SUFFICIENT = "sufficient"
    INSUFFICIENT = "insufficient"


class ResponseType(StrEnum):
    GROUNDED = "grounded"
    INSUFFICIENT_CONTEXT = "insufficient_context"
