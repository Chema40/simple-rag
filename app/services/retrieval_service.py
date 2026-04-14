from app.domain.models import RetrievedContext
from app.rag.retriever import Retriever


class RetrievalService:
    """Application service for semantic retrieval use-cases."""

    def __init__(self, retriever: Retriever) -> None:
        self._retriever = retriever

    def retrieve(self, query: str, namespace: str, top_k: int) -> RetrievedContext:
        return self._retriever.retrieve(namespace=namespace, query=query, top_k=top_k)
