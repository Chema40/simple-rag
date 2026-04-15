from app.domain.models import RetrievedChunk, RetrievedContext
from app.rag.embedder import Embedder
from app.rag.vector_store import VectorStore


class Retriever:
    """Recuperación semántica usando embedder y vector store configurados."""

    def __init__(self, embedder: Embedder, vector_store: VectorStore) -> None:
        """Inyecta componentes de embeddings y almacenamiento vectorial."""
        self._embedder = embedder
        self._vector_store = vector_store

    def index_chunks(
        self,
        namespace: str,
        chunk_ids: list[str],
        document_ids: list[str],
        texts: list[str],
        metadatas: list[dict] | None = None,
    ) -> int:
        """Genera embeddings y persiste los chunks en el vector store."""
        if not chunk_ids:
            return 0
        payload_metadatas = metadatas or [{} for _ in chunk_ids]
        embeddings = self._embedder.embed_documents(texts)
        self._vector_store.upsert(
            namespace=namespace,
            chunk_ids=chunk_ids,
            document_ids=document_ids,
            texts=texts,
            embeddings=embeddings,
            metadatas=payload_metadatas,
        )
        return len(chunk_ids)

    def retrieve(self, namespace: str, query: str, top_k: int) -> RetrievedContext:
        """Recupera los chunks más relevantes para una consulta."""
        query_embedding = self._embedder.embed_query(query)
        chunks: list[RetrievedChunk] = self._vector_store.query(
            namespace=namespace,
            query_embedding=query_embedding,
            top_k=top_k,
        )
        return RetrievedContext(query_used=query, chunks=chunks)
