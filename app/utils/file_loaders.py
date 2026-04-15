import json
from io import BytesIO
from pathlib import Path


SUPPORTED_EXTENSIONS = {".txt", ".md", ".json", ".pdf", ".docx"}


def load_text_file(path: Path) -> str:
    """Carga texto plano desde disco usando codificación UTF-8."""
    return path.read_text(encoding="utf-8")


def load_json_file(path: Path) -> str:
    """Carga un JSON desde disco y lo devuelve serializado como texto."""
    content = json.loads(path.read_text(encoding="utf-8"))
    return json.dumps(content, ensure_ascii=False)


def load_document(path: Path) -> str:
    """Carga un documento local según su extensión soportada."""
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file extension: {suffix}")
    if suffix == ".json":
        return load_json_file(path)
    if suffix == ".pdf":
        return _extract_pdf_text(path.read_bytes())
    if suffix == ".docx":
        return _extract_docx_text(path.read_bytes())
    return load_text_file(path)


def load_uploaded_document(filename: str, content: bytes) -> str:
    """Carga un documento subido en memoria según su extensión."""
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file extension: {suffix}")
    if suffix == ".json":
        payload = json.loads(content.decode("utf-8"))
        return json.dumps(payload, ensure_ascii=False)
    if suffix in {".txt", ".md"}:
        return content.decode("utf-8")
    if suffix == ".pdf":
        return _extract_pdf_text(content)
    if suffix == ".docx":
        return _extract_docx_text(content)
    raise ValueError(f"Unsupported file extension: {suffix}")


def _extract_pdf_text(content: bytes) -> str:
    """Extrae texto de un PDF en memoria."""
    try:
        from pypdf import PdfReader
    except ImportError as error:
        raise RuntimeError("pypdf package is not installed") from error

    reader = PdfReader(BytesIO(content))
    return "\n".join((page.extract_text() or "") for page in reader.pages).strip()


def _extract_docx_text(content: bytes) -> str:
    """Extrae texto de un DOCX en memoria."""
    try:
        from docx import Document
    except ImportError as error:
        raise RuntimeError("python-docx package is not installed") from error

    document = Document(BytesIO(content))
    return "\n".join(paragraph.text for paragraph in document.paragraphs).strip()


def load_documents_from_directory(directory: Path) -> list[tuple[Path, str]]:
    """Carga todos los documentos soportados dentro de un directorio."""
    documents: list[tuple[Path, str]] = []
    for file_path in sorted(directory.iterdir()):
        if not file_path.is_file() or file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        documents.append((file_path, load_document(file_path)))
    return documents
