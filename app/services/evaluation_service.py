from statistics import mean

from app.domain.enums import ContextStatus
from app.domain.models import EvaluationResult
from app.schemas.evaluation import EvaluationCaseItem, EvaluationSummaryResponse
from app.services.answer_service import AnswerService


class EvaluationService:
    """Ejecuta una evaluación ligera y reproducible sobre un dataset."""

    def __init__(self, answer_service: AnswerService) -> None:
        """Recibe el servicio de respuestas a evaluar."""
        self._answer_service = answer_service

    def run(self, cases: list[EvaluationCaseItem], namespace: str) -> EvaluationSummaryResponse:
        """Ejecuta todos los casos y devuelve métricas agregadas y por caso."""
        results: list[EvaluationResult] = []

        for case in cases:
            answer_result = self._answer_service.answer(
                question=case.question,
                namespace=namespace,
            )
            has_sufficient_context = answer_result.context_status == ContextStatus.SUFFICIENT
            relevance = self._compute_relevance(case.question, answer_result.answer)
            groundedness = self._compute_groundedness(
                answer_result.answer,
                [source.text for source in answer_result.sources],
                has_sufficient_context,
            )
            expected_match_score = self._compute_expected_answer_match(
                expected_answer=case.expected_answer,
                answer=answer_result.answer,
            )
            passes_context = has_sufficient_context == case.should_have_context
            passes_expected_match = (
                expected_match_score is None or expected_match_score >= 0.5
            )
            passed = passes_context and passes_expected_match
            notes = None
            if expected_match_score is not None:
                notes = f"expected_match_score={expected_match_score:.4f}"
            results.append(
                EvaluationResult(
                    case_id=case.case_id,
                    relevance_score=relevance,
                    groundedness_score=groundedness,
                    had_enough_context=has_sufficient_context,
                    passed=passed,
                    notes=notes,
                )
            )

        if not results:
            return EvaluationSummaryResponse(
                total_cases=0,
                avg_relevance=0.0,
                avg_groundedness=0.0,
                pass_rate=0.0,
                results=[],
            )

        avg_relevance = mean(result.relevance_score for result in results)
        avg_groundedness = mean(result.groundedness_score for result in results)
        pass_rate = mean(1.0 if result.passed else 0.0 for result in results)

        return EvaluationSummaryResponse(
            total_cases=len(results),
            avg_relevance=round(avg_relevance, 4),
            avg_groundedness=round(avg_groundedness, 4),
            pass_rate=round(pass_rate, 4),
            results=[
                {
                    "case_id": result.case_id,
                    "relevance_score": result.relevance_score,
                    "groundedness_score": result.groundedness_score,
                    "had_enough_context": result.had_enough_context,
                    "passed": result.passed,
                    "notes": result.notes,
                }
                for result in results
            ],
        )

    def _compute_relevance(self, question: str, answer: str) -> float:
        """Calcula relevancia por solapamiento simple entre pregunta y respuesta."""
        question_terms = {term for term in question.lower().split() if len(term) > 2}
        answer_terms = {term for term in answer.lower().split() if len(term) > 2}
        if not question_terms:
            return 0.0
        overlap = len(question_terms.intersection(answer_terms))
        return round(min(1.0, overlap / len(question_terms)), 4)

    def _compute_groundedness(
        self, answer: str, context_chunks: list[str], had_enough_context: bool
    ) -> float:
        """Estima groundedness según solapamiento con contexto o respuesta de insuficiencia."""
        if not had_enough_context:
            lowered = answer.lower()
            insufficient_markers = (
                "not have enough",
                "do not have enough",
                "insufficient context",
                "no tengo suficiente",
                "contexto insuficiente",
            )
            return 1.0 if any(marker in lowered for marker in insufficient_markers) else 0.0
        if not context_chunks:
            return 0.0
        answer_tokens = {token for token in answer.lower().split() if len(token) > 3}
        if not answer_tokens:
            return 0.0
        context_tokens: set[str] = set()
        for chunk in context_chunks:
            context_tokens.update(token for token in chunk.lower().split() if len(token) > 3)
        overlap = len(answer_tokens.intersection(context_tokens))
        return round(min(1.0, overlap / len(answer_tokens)), 4)

    def _compute_expected_answer_match(self, expected_answer: str | None, answer: str) -> float | None:
        """Calcula coincidencia con la respuesta esperada si está disponible."""
        if not expected_answer:
            return None
        expected_tokens = {
            token for token in expected_answer.lower().split() if len(token) > 2
        }
        if not expected_tokens:
            return None
        answer_tokens = {
            token for token in answer.lower().split() if len(token) > 2
        }
        overlap = len(expected_tokens.intersection(answer_tokens))
        return round(min(1.0, overlap / len(expected_tokens)), 4)
