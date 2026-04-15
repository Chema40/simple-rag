import pytest

from app.core.exceptions import IngestionError
from app.domain.models import DocumentChunk
from app.schemas.documents import DocumentItem
from app.services.ingestion_service import IngestionService


class _ChunkerStub:
    def __init__(self, chunks_by_text: dict[str, list[str]]) -> None:
        self._chunks_by_text = chunks_by_text

    def split(self, document_id: str, text: str) -> list[DocumentChunk]:
        templates = self._chunks_by_text.get(text, [])
        return [
            DocumentChunk(
                chunk_id=f"{document_id}-{idx}",
                document_id=document_id,
                text=value,
                metadata={"chunk_index": idx},
            )
            for idx, value in enumerate(templates)
        ]


class _RetrieverStub:
    def __init__(self) -> None:
        self.calls: list[dict[str, object]] = []

    def index_chunks(
        self,
        namespace: str,
        chunk_ids: list[str],
        document_ids: list[str],
        texts: list[str],
        metadatas: list[dict],
    ) -> int:
        self.calls.append(
            {
                "namespace": namespace,
                "chunk_ids": chunk_ids,
                "document_ids": document_ids,
                "texts": texts,
                "metadatas": metadatas,
            }
        )
        return len(chunk_ids)


def test_ingestion_service_indexes_chunks():
    chunker = _ChunkerStub({"texto uno": ["a", "b"], "texto dos": ["c"]})
    retriever = _RetrieverStub()
    service = IngestionService(chunker=chunker, retriever=retriever)
    documents = [
        DocumentItem(id="doc-1", text="texto uno", source="s1"),
        DocumentItem(id="doc-2", text="texto dos", source="s2"),
    ]

    result = service.ingest(documents=documents, namespace="default")

    assert result.namespace == "default"
    assert result.ingested_documents == 2
    assert result.created_chunks == 3
    assert len(retriever.calls) == 1
    assert retriever.calls[0]["namespace"] == "default"


def test_ingestion_service_rejects_empty_documents():
    service = IngestionService(chunker=_ChunkerStub({}), retriever=_RetrieverStub())

    with pytest.raises(IngestionError, match="No documents were provided"):
        service.ingest(documents=[], namespace="default")


def test_ingestion_service_fails_when_no_chunks_created():
    service = IngestionService(chunker=_ChunkerStub({}), retriever=_RetrieverStub())
    documents = [DocumentItem(text="sin chunks")]

    with pytest.raises(IngestionError, match="No non-empty chunks were generated"):
        service.ingest(documents=documents, namespace="default")
