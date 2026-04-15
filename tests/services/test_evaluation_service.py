from app.domain.enums import ContextStatus, RagDecision, ResponseType
from app.domain.models import AnswerResult, RetrievedChunk
from app.schemas.evaluation import EvaluationCaseItem
from app.services.evaluation_service import EvaluationService


class _AnswerServiceStub:
    def answer(
        self,
        question: str,
        namespace: str,
        top_k: int | None = None,
    ) -> AnswerResult:
        del namespace, top_k
        if "sin contexto" in question:
            return AnswerResult(
                answer=(
                    "No tengo suficiente contexto confiable en los documentos "
                    "indexados para responder esta pregunta."
                ),
                decision=RagDecision.USE_RAG,
                context_status=ContextStatus.INSUFFICIENT,
                response_type=ResponseType.INSUFFICIENT_CONTEXT,
                rewritten_query=None,
                sources=[],
            )
        return AnswerResult(
            answer="documento politica vacaciones",
            decision=RagDecision.USE_RAG,
            context_status=ContextStatus.SUFFICIENT,
            response_type=ResponseType.GROUNDED,
            rewritten_query=None,
            sources=[
                RetrievedChunk(
                    chunk_id="chunk-1",
                    document_id="doc-1",
                    text="politica vacaciones documento interno",
                    score=0.9,
                    metadata={},
                )
            ],
        )


def test_evaluation_service_returns_aggregated_summary():
    service = EvaluationService(answer_service=_AnswerServiceStub())
    cases = [
        EvaluationCaseItem(
            case_id="1",
            question="documento vacaciones",
            should_have_context=True,
        ),
        EvaluationCaseItem(
            case_id="2",
            question="pregunta sin contexto",
            should_have_context=False,
        ),
    ]

    summary = service.run(cases=cases, namespace="default")

    assert summary.total_cases == 2
    assert len(summary.results) == 2
    assert 0.0 <= summary.avg_relevance <= 1.0
    assert 0.0 <= summary.avg_groundedness <= 1.0
    assert summary.pass_rate == 1.0
    assert summary.results[0].notes is None


def test_evaluation_service_handles_empty_dataset():
    service = EvaluationService(answer_service=_AnswerServiceStub())
    summary = service.run(cases=[], namespace="default")

    assert summary.total_cases == 0
    assert summary.avg_relevance == 0.0
    assert summary.avg_groundedness == 0.0
    assert summary.pass_rate == 0.0
    assert summary.results == []


def test_evaluation_service_uses_expected_answer_for_pass_fail():
    service = EvaluationService(answer_service=_AnswerServiceStub())
    cases = [
        EvaluationCaseItem(
            case_id="1",
            question="documento vacaciones",
            expected_answer="resultado inexistente",
            should_have_context=True,
        )
    ]

    summary = service.run(cases=cases, namespace="default")

    assert summary.total_cases == 1
    assert summary.pass_rate == 0.0
    assert summary.results[0].passed is False
    assert summary.results[0].notes is not None
    assert "expected_match_score=" in summary.results[0].notes
