from app.domain.enums import ContextStatus, RagDecision, ResponseType
from app.domain.models import AnswerResult, RetrievedChunk, RetrievedContext
from app.services.agent_service import AgentService
from app.services.llm_service import LLMService
from app.services.retrieval_service import RetrievalService


class AnswerService:
    """Orquesta el flujo de `/ask` con lógica de agente simple."""

    def __init__(
        self,
        retrieval_service: RetrievalService,
        llm_service: LLMService,
        agent_service: AgentService,
        default_top_k: int = 4,
    ) -> None:
        """Inyecta dependencias necesarias para responder preguntas."""
        self._retrieval_service = retrieval_service
        self._llm_service = llm_service
        self._agent_service = agent_service
        self._default_top_k = default_top_k

    def answer(self, question: str, namespace: str, top_k: int | None = None) -> AnswerResult:
        """Responde una pregunta usando modo directo o RAG con un reintento."""
        effective_top_k = top_k or self._default_top_k
        decision = self._agent_service.decide_rag_usage(question)
        if decision == RagDecision.DIRECT_ANSWER:
            answer = self._llm_service.answer_without_rag(question)
            return AnswerResult(
                answer=answer,
                decision=decision,
                context_status=ContextStatus.SUFFICIENT,
                response_type=ResponseType.GROUNDED,
                rewritten_query=None,
                sources=[],
            )

        initial_context = self._retrieve(
            query=question, namespace=namespace, top_k=effective_top_k
        )
        initial_status = self._agent_service.evaluate_context(initial_context.chunks)
        if initial_status == ContextStatus.SUFFICIENT:
            return self._build_grounded_answer(
                question=question,
                context=initial_context,
                rewritten_query=None,
            )

        retry_plan = self._agent_service.build_retry_plan(
            question=question,
            chunks=initial_context.chunks,
            rewritten_query=None,
        )
        if not retry_plan.should_retry:
            return self._build_insufficient_context_answer(
                chunks=initial_context.chunks,
                rewritten_query=None,
            )

        rewritten_query = self._llm_service.rewrite_query(question)
        retry_context = self._retrieve(
            query=rewritten_query, namespace=namespace, top_k=effective_top_k
        )
        retry_status = self._agent_service.evaluate_context(retry_context.chunks)
        if retry_status == ContextStatus.SUFFICIENT:
            return self._build_grounded_answer(
                question=question,
                context=retry_context,
                rewritten_query=rewritten_query,
            )

        return self._build_insufficient_context_answer(
            chunks=retry_context.chunks,
            rewritten_query=rewritten_query,
        )

    def _retrieve(self, query: str, namespace: str, top_k: int) -> RetrievedContext:
        """Recupera los chunks de contexto más relevantes para una consulta."""
        return self._retrieval_service.retrieve(query=query, namespace=namespace, top_k=top_k)

    def _build_grounded_answer(
        self,
        question: str,
        context: RetrievedContext,
        rewritten_query: str | None,
    ) -> AnswerResult:
        """Construye una respuesta final apoyada en contexto recuperado."""
        answer = self._llm_service.answer_with_context(
            question=question,
            context_chunks=[chunk.text for chunk in context.chunks],
        )
        return AnswerResult(
            answer=answer,
            decision=RagDecision.USE_RAG,
            context_status=ContextStatus.SUFFICIENT,
            response_type=ResponseType.GROUNDED,
            rewritten_query=rewritten_query,
            sources=context.chunks,
        )

    def _build_insufficient_context_answer(
        self,
        chunks: list[RetrievedChunk],
        rewritten_query: str | None,
    ) -> AnswerResult:
        """Construye una respuesta controlada cuando falta contexto suficiente."""
        return AnswerResult(
            answer=self._llm_service.insufficient_context_answer(),
            decision=RagDecision.USE_RAG,
            context_status=ContextStatus.INSUFFICIENT,
            response_type=ResponseType.INSUFFICIENT_CONTEXT,
            rewritten_query=rewritten_query,
            sources=chunks,
        )
