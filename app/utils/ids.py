import hashlib
import uuid


def generate_uuid() -> str:
    """Genera un identificador UUID sin guiones."""
    return uuid.uuid4().hex


def stable_document_id(text: str, source: str | None = None) -> str:
    """Genera un ID estable para un documento a partir de su contenido."""
    raw = f"{source or ''}::{text}".encode("utf-8")
    digest = hashlib.sha256(raw).hexdigest()[:16]
    return f"doc_{digest}"


def stable_chunk_id(document_id: str, index: int, chunk_text: str) -> str:
    """Genera un ID estable para un chunk usando documento, índice y texto."""
    raw = f"{document_id}:{index}:{chunk_text}".encode("utf-8")
    digest = hashlib.sha256(raw).hexdigest()[:16]
    return f"chunk_{digest}"
