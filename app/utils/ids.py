import hashlib
import uuid


def generate_uuid() -> str:
    return uuid.uuid4().hex


def stable_document_id(text: str, source: str | None = None) -> str:
    raw = f"{source or ''}::{text}".encode("utf-8")
    digest = hashlib.sha256(raw).hexdigest()[:16]
    return f"doc_{digest}"


def stable_chunk_id(document_id: str, index: int, chunk_text: str) -> str:
    raw = f"{document_id}:{index}:{chunk_text}".encode("utf-8")
    digest = hashlib.sha256(raw).hexdigest()[:16]
    return f"chunk_{digest}"
