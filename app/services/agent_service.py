from app.domain.enums import ContextStatus, RagDecision
from app.domain.models import AgentPlan, RetrievedChunk


class AgentService:
    """Implementa una política simple y explícita de decisión RAG."""

    def __init__(
        self,
        minimum_retrieved_chunks: int = 1,
        minimum_score: float = 0.55,
    ) -> None:
        """Configura umbrales mínimos para validar suficiencia de contexto."""
        self._minimum_retrieved_chunks = minimum_retrieved_chunks
        self._minimum_score = minimum_score

    def decide_rag_usage(self, question: str) -> RagDecision:
        """Decide si una pregunta puede resolverse sin usar RAG."""
        normalized = question.strip().lower()
        greetings = {"hola", "hello", "hi", "buenas"}
        if normalized in greetings:
            return RagDecision.DIRECT_ANSWER
        return RagDecision.USE_RAG

    def evaluate_context(self, chunks: list[RetrievedChunk]) -> ContextStatus:
        """Evalúa si el contexto recuperado es suficiente para responder."""
        if len(chunks) < self._minimum_retrieved_chunks:
            return ContextStatus.INSUFFICIENT
        best_score = max(chunk.score for chunk in chunks)
        if best_score < self._minimum_score:
            return ContextStatus.INSUFFICIENT
        return ContextStatus.SUFFICIENT

    def build_retry_plan(
        self,
        question: str,
        chunks: list[RetrievedChunk],
        rewritten_query: str | None,
    ) -> AgentPlan:
        """Construye el plan de reintento según suficiencia y estado de rewrite."""
        status = self.evaluate_context(chunks)
        if status == ContextStatus.SUFFICIENT:
            return AgentPlan(
                decision=RagDecision.USE_RAG,
                rewritten_query=rewritten_query,
                should_retry=False,
            )

        if rewritten_query:
            return AgentPlan(
                decision=RagDecision.USE_RAG,
                rewritten_query=rewritten_query,
                should_retry=False,
            )

        return AgentPlan(
            decision=RagDecision.USE_RAG,
            rewritten_query=question,
            should_retry=True,
        )
