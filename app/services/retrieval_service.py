from app.domain.models import RetrievedContext
from app.rag.retriever import Retriever


class RetrievalService:
    """Servicio de aplicación para casos de uso de recuperación semántica."""

    def __init__(self, retriever: Retriever) -> None:
        """Inyecta el componente retriever."""
        self._retriever = retriever

    def retrieve(self, query: str, namespace: str, top_k: int) -> RetrievedContext:
        """Recupera el contexto relevante para una consulta y namespace."""
        return self._retriever.retrieve(namespace=namespace, query=query, top_k=top_k)
