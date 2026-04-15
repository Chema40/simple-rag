import hashlib
import math
from typing import Protocol


class Embedder(Protocol):
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Devuelve un embedding por cada texto de entrada."""

    def embed_query(self, text: str) -> list[float]:
        """Devuelve el embedding de una única consulta."""


class HashEmbedder:
    """Embedder determinista local útil para tests y modo offline."""

    def __init__(self, dimensions: int = 64) -> None:
        """Configura la dimensionalidad del embedding hash."""
        if dimensions <= 0:
            raise ValueError("dimensions must be > 0")
        self._dimensions = dimensions

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Genera embeddings para una lista de textos."""
        return [self._embed(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        """Genera embedding para una consulta individual."""
        return self._embed(text)

    def _embed(self, text: str) -> list[float]:
        """Genera vector hash normalizado para un texto."""
        values: list[float] = []
        for index in range(self._dimensions):
            digest = hashlib.sha256(f"{index}:{text}".encode("utf-8")).digest()
            integer = int.from_bytes(digest[:4], "big")
            values.append((integer / 2**32) * 2 - 1)
        norm = math.sqrt(sum(value * value for value in values)) or 1.0
        return [value / norm for value in values]


class OpenAIEmbedder:
    """Adaptador de embeddings OpenAI con interfaz mínima sustituible."""

    def __init__(self, api_key: str, model: str = "text-embedding-3-small") -> None:
        """Inicializa cliente OpenAI y modelo de embeddings."""
        try:
            from openai import OpenAI
        except ImportError as error:
            raise RuntimeError("openai package is not installed") from error

        self._client = OpenAI(api_key=api_key)
        self._model = model

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Solicita embeddings de múltiples textos a OpenAI."""
        if not texts:
            return []
        response = self._client.embeddings.create(model=self._model, input=texts)
        return [item.embedding for item in response.data]

    def embed_query(self, text: str) -> list[float]:
        """Solicita el embedding de una consulta a OpenAI."""
        response = self._client.embeddings.create(model=self._model, input=[text])
        return response.data[0].embedding
