from app.domain.models import RetrievedChunk, RetrievedContext
from app.services.retrieval_service import RetrievalService


class _RetrieverStub:
    def __init__(self) -> None:
        self.last_call: dict[str, object] | None = None

    def retrieve(self, namespace: str, query: str, top_k: int) -> RetrievedContext:
        self.last_call = {"namespace": namespace, "query": query, "top_k": top_k}
        return RetrievedContext(
            query_used=query,
            chunks=[
                RetrievedChunk(
                    chunk_id="chunk-1",
                    document_id="doc-1",
                    text="contenido",
                    score=0.8,
                    metadata={},
                )
            ],
        )


def test_retrieval_service_delegates_to_retriever():
    retriever = _RetrieverStub()
    service = RetrievalService(retriever=retriever)

    context = service.retrieve(query="consulta", namespace="default", top_k=2)

    assert retriever.last_call == {"namespace": "default", "query": "consulta", "top_k": 2}
    assert context.query_used == "consulta"
    assert len(context.chunks) == 1
