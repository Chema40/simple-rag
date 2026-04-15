from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_answer_service
from app.domain.enums import ContextStatus, RagDecision
from app.schemas.ask import AskRequest, AskResponse
from app.schemas.documents import SourceItem
from app.services.answer_service import AnswerService

router = APIRouter(tags=["ask"])


@router.post(
    "/ask",
    response_model=AskResponse,
    status_code=status.HTTP_200_OK,
)
def ask_question(
    request: AskRequest,
    answer_service: AnswerService = Depends(get_answer_service),
) -> AskResponse:
    """Gestiona `/ask` y adapta la salida del servicio al contrato HTTP."""
    try:
        result = answer_service.answer(
            question=request.question,
            namespace=request.namespace,
            top_k=request.top_k,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error

    sources = [
        SourceItem(
            chunk_id=source.chunk_id,
            document_id=source.document_id,
            text=source.text,
            score=source.score,
            metadata=source.metadata,
        )
        for source in result.sources
    ]
    return AskResponse(
        answer=result.answer,
        used_rag=result.decision == RagDecision.USE_RAG,
        context_sufficient=result.context_status == ContextStatus.SUFFICIENT,
        rewritten_query=result.rewritten_query,
        sources=sources,
    )
