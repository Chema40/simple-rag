from app.domain.models import DocumentChunk
from app.utils.ids import stable_chunk_id
from app.utils.text import clean_text


class TextChunker:
    """Chunker simple basado en caracteres con solapamiento configurable."""

    def __init__(self, chunk_size: int = 800, chunk_overlap: int = 120) -> None:
        """Valida y configura tamaño de chunk y solapamiento."""
        if chunk_size <= 0:
            raise ValueError("chunk_size must be > 0")
        if chunk_overlap < 0:
            raise ValueError("chunk_overlap must be >= 0")
        if chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size")
        self._chunk_size = chunk_size
        self._chunk_overlap = chunk_overlap

    def split(self, document_id: str, text: str) -> list[DocumentChunk]:
        """Divide un documento en chunks estables para indexación."""
        normalized = clean_text(text)
        if not normalized:
            return []

        chunks: list[DocumentChunk] = []
        step = self._chunk_size - self._chunk_overlap
        start = 0
        index = 0

        while start < len(normalized):
            end = start + self._chunk_size
            chunk_text = normalized[start:end].strip()
            if chunk_text:
                chunks.append(
                    DocumentChunk(
                        chunk_id=stable_chunk_id(document_id, index, chunk_text),
                        document_id=document_id,
                        text=chunk_text,
                        metadata={"chunk_index": index, "start": start, "end": end},
                    )
                )
                index += 1
            start += step
        return chunks
