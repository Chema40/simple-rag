from app.core.exceptions import IngestionError
from app.domain.models import IngestionResult
from app.rag.chunker import TextChunker
from app.rag.retriever import Retriever
from app.schemas.documents import DocumentItem
from app.utils.ids import stable_document_id


class IngestionService:
    """Orquesta la ingestión de documentos en el vector store."""

    def __init__(self, chunker: TextChunker, retriever: Retriever) -> None:
        """Inyecta chunker y retriever para el pipeline de ingestión."""
        self._chunker = chunker
        self._retriever = retriever

    def ingest(self, documents: list[DocumentItem], namespace: str) -> IngestionResult:
        """Trocea, embebe y persiste documentos dentro de un namespace."""
        if not documents:
            raise IngestionError("No documents were provided for ingestion.")

        chunk_ids: list[str] = []
        document_ids: list[str] = []
        texts: list[str] = []
        chunk_metadatas: list[dict] = []
        ingested_documents = 0

        for document in documents:
            document_id = document.id or stable_document_id(
                text=document.text, source=document.source
            )
            chunks = self._chunker.split(document_id=document_id, text=document.text)
            if not chunks:
                continue

            for chunk in chunks:
                chunk_ids.append(chunk.chunk_id)
                document_ids.append(chunk.document_id)
                texts.append(chunk.text)
                metadata = {"source": document.source, **document.metadata, **chunk.metadata}
                chunk_metadatas.append(metadata)
            ingested_documents += 1

        if not chunk_ids:
            raise IngestionError("No non-empty chunks were generated from documents.")

        created_chunks = self._retriever.index_chunks(
            namespace=namespace,
            chunk_ids=chunk_ids,
            document_ids=document_ids,
            texts=texts,
            metadatas=chunk_metadatas,
        )

        return IngestionResult(
            namespace=namespace,
            ingested_documents=ingested_documents,
            created_chunks=created_chunks,
        )
