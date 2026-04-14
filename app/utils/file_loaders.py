import json
from pathlib import Path


SUPPORTED_EXTENSIONS = {".txt", ".md", ".json"}


def load_text_file(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def load_json_file(path: Path) -> str:
    content = json.loads(path.read_text(encoding="utf-8"))
    return json.dumps(content, ensure_ascii=False)


def load_document(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file extension: {suffix}")
    if suffix == ".json":
        return load_json_file(path)
    return load_text_file(path)


def load_documents_from_directory(directory: Path) -> list[tuple[Path, str]]:
    documents: list[tuple[Path, str]] = []
    for file_path in sorted(directory.iterdir()):
        if not file_path.is_file() or file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        documents.append((file_path, load_document(file_path)))
    return documents
