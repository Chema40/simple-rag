from app.rag.embedder import HashEmbedder
from app.rag.retriever import Retriever
from app.rag.vector_store import InMemoryVectorStore


def test_retriever_returns_relevant_results():
    retriever = Retriever(embedder=HashEmbedder(dimensions=32), vector_store=InMemoryVectorStore())
    retriever.index_chunks(
        namespace="default",
        chunk_ids=["chunk-1", "chunk-2"],
        document_ids=["doc-1", "doc-2"],
        texts=["python fastapi api", "receta de cocina"],
        metadatas=[{"source": "a"}, {"source": "b"}],
    )

    result = retriever.retrieve(namespace="default", query="fastapi python", top_k=1)

    assert result.query_used == "fastapi python"
    assert len(result.chunks) == 1
    assert result.chunks[0].chunk_id in {"chunk-1", "chunk-2"}
    assert 0.0 <= result.chunks[0].score <= 1.0


def test_retriever_returns_empty_when_namespace_has_no_data():
    retriever = Retriever(embedder=HashEmbedder(dimensions=16), vector_store=InMemoryVectorStore())

    result = retriever.retrieve(namespace="missing", query="anything", top_k=3)

    assert result.query_used == "anything"
    assert result.chunks == []
