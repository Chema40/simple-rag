import re


def normalize_whitespace(text: str) -> str:
    """Normaliza espacios repetidos y recorta los extremos del texto."""

    compact = re.sub(r"\s+", " ", text)
    return compact.strip()


def clean_text(text: str) -> str:
    """Aplica una normalización ligera antes de chunking y embeddings."""

    return normalize_whitespace(text)
