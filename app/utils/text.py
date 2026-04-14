import re


def normalize_whitespace(text: str) -> str:
    """Collapse repeated whitespace and trim text."""

    compact = re.sub(r"\s+", " ", text)
    return compact.strip()


def clean_text(text: str) -> str:
    """Apply light text normalization used before chunking/embedding."""

    return normalize_whitespace(text)
