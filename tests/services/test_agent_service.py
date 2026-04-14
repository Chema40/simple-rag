from app.domain.enums import ContextStatus, RagDecision
from app.domain.models import RetrievedChunk
from app.services.agent_service import AgentService


def _chunk(score: float) -> RetrievedChunk:
    return RetrievedChunk(
        chunk_id="chunk-1",
        document_id="doc-1",
        text="texto",
        score=score,
        metadata={},
    )


def test_agent_decides_direct_answer_for_greeting():
    service = AgentService()
    assert service.decide_rag_usage("hola") == RagDecision.DIRECT_ANSWER


def test_agent_decides_use_rag_for_regular_question():
    service = AgentService()
    assert service.decide_rag_usage("Que dice el documento?") == RagDecision.USE_RAG


def test_agent_evaluates_context_sufficiency():
    service = AgentService(minimum_retrieved_chunks=1, minimum_score=0.6)
    assert service.evaluate_context([_chunk(0.61)]) == ContextStatus.SUFFICIENT
    assert service.evaluate_context([_chunk(0.3)]) == ContextStatus.INSUFFICIENT


def test_agent_builds_retry_plan_when_context_is_insufficient():
    service = AgentService()
    plan = service.build_retry_plan(
        question="pregunta original",
        chunks=[_chunk(0.2)],
        rewritten_query=None,
    )

    assert plan.should_retry is True
    assert plan.decision == RagDecision.USE_RAG
    assert plan.rewritten_query == "pregunta original"
