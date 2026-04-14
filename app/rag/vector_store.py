import math
from collections import defaultdict
from pathlib import Path
from typing import Protocol

from app.domain.models import RetrievedChunk


class VectorStore(Protocol):
    def upsert(
        self,
        namespace: str,
        chunk_ids: list[str],
        document_ids: list[str],
        texts: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict],
    ) -> None:
        """Persist chunks with vectors."""

    def query(
        self, namespace: str, query_embedding: list[float], top_k: int
    ) -> list[RetrievedChunk]:
        """Retrieve top-k chunks for the query embedding."""


class InMemoryVectorStore:
    """Simple vector store used for tests and local debugging."""

    def __init__(self) -> None:
        self._data: dict[str, list[tuple[RetrievedChunk, list[float]]]] = defaultdict(list)

    def upsert(
        self,
        namespace: str,
        chunk_ids: list[str],
        document_ids: list[str],
        texts: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict],
    ) -> None:
        existing = {item[0].chunk_id: item for item in self._data[namespace]}
        for chunk_id, document_id, text, embedding, metadata in zip(
            chunk_ids, document_ids, texts, embeddings, metadatas, strict=True
        ):
            chunk = RetrievedChunk(
                chunk_id=chunk_id,
                document_id=document_id,
                text=text,
                score=0.0,
                metadata=metadata,
            )
            existing[chunk_id] = (chunk, embedding)
        self._data[namespace] = list(existing.values())

    def query(
        self, namespace: str, query_embedding: list[float], top_k: int
    ) -> list[RetrievedChunk]:
        candidates = self._data.get(namespace, [])
        scored: list[RetrievedChunk] = []
        for chunk, embedding in candidates:
            score = _cosine_similarity(query_embedding, embedding)
            scored.append(
                RetrievedChunk(
                    chunk_id=chunk.chunk_id,
                    document_id=chunk.document_id,
                    text=chunk.text,
                    score=max(0.0, min(1.0, (score + 1) / 2)),
                    metadata=chunk.metadata,
                )
            )
        scored.sort(key=lambda item: item.score, reverse=True)
        return scored[:top_k]


class ChromaVectorStore:
    """Chroma-backed persistent vector store."""

    def __init__(self, persist_directory: Path, collection_name: str) -> None:
        try:
            import chromadb
        except ImportError as error:
            raise RuntimeError("chromadb package is not installed") from error

        persist_directory.mkdir(parents=True, exist_ok=True)
        self._client = chromadb.PersistentClient(path=str(persist_directory))
        self._base_collection_name = collection_name

    def upsert(
        self,
        namespace: str,
        chunk_ids: list[str],
        document_ids: list[str],
        texts: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict],
    ) -> None:
        collection = self._get_collection(namespace)
        payload_metadatas = []
        for document_id, metadata in zip(document_ids, metadatas, strict=True):
            payload = {"document_id": document_id}
            payload.update(metadata)
            payload_metadatas.append(payload)

        collection.upsert(
            ids=chunk_ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=payload_metadatas,
        )

    def query(
        self, namespace: str, query_embedding: list[float], top_k: int
    ) -> list[RetrievedChunk]:
        collection = self._get_collection(namespace)
        result = collection.query(query_embeddings=[query_embedding], n_results=top_k)

        ids = result.get("ids", [[]])[0]
        documents = result.get("documents", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]

        chunks: list[RetrievedChunk] = []
        for chunk_id, text, metadata, distance in zip(
            ids, documents, metadatas, distances, strict=False
        ):
            metadata = metadata or {}
            document_id = str(metadata.get("document_id", "unknown"))
            score = _distance_to_score(float(distance))
            chunks.append(
                RetrievedChunk(
                    chunk_id=chunk_id,
                    document_id=document_id,
                    text=text,
                    score=score,
                    metadata=metadata,
                )
            )
        return chunks

    def _get_collection(self, namespace: str):
        name = f"{self._base_collection_name}_{namespace}"
        return self._client.get_or_create_collection(name=name)


def _cosine_similarity(left: list[float], right: list[float]) -> float:
    if len(left) != len(right):
        raise ValueError("Embedding dimensions must match")
    numerator = sum(a * b for a, b in zip(left, right, strict=True))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return numerator / (left_norm * right_norm)


def _distance_to_score(distance: float) -> float:
    score = 1.0 / (1.0 + max(distance, 0.0))
    return max(0.0, min(1.0, score))
