import json
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, status
from pydantic import ValidationError
from starlette.datastructures import UploadFile as StarletteUploadFile

from app.api.deps import get_ingestion_service
from app.core.exceptions import IngestionError
from app.schemas.documents import DocumentItem
from app.schemas.ingest import IngestRequest, IngestResponse
from app.services.ingestion_service import IngestionService
from app.utils.file_loaders import load_uploaded_document

router = APIRouter(tags=["ingest"])
MAX_UPLOAD_FILE_SIZE_BYTES = 10 * 1024 * 1024


@router.post(
    "/ingest",
    response_model=IngestResponse,
    status_code=status.HTTP_200_OK,
)
async def ingest_documents(
    request: Request,
    ingestion_service: IngestionService = Depends(get_ingestion_service),
) -> IngestResponse:
    """Gestiona `/ingest` aceptando JSON de documentos o multipart de archivos."""
    try:
        namespace, documents = await _parse_ingest_input(request)
        result = ingestion_service.ingest(documents=documents, namespace=namespace)
    except IngestionError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error
    except ValidationError as error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=error.errors(),
        ) from error

    return IngestResponse(
        status="ok",
        namespace=result.namespace,
        ingested_documents=result.ingested_documents,
        created_chunks=result.created_chunks,
    )


async def _parse_ingest_input(request: Request) -> tuple[str, list[DocumentItem]]:
    """Selecciona estrategia de parsing según el `Content-Type` recibido."""
    content_type = request.headers.get("content-type", "")
    if content_type.startswith("multipart/form-data"):
        return await _parse_multipart_ingest_input(request)
    return await _parse_json_ingest_input(request)


async def _parse_json_ingest_input(request: Request) -> tuple[str, list[DocumentItem]]:
    """Parsea y valida el payload JSON del endpoint de ingestión."""
    payload = await request.json()
    ingest_request = IngestRequest.model_validate(payload)
    return ingest_request.namespace, ingest_request.documents


async def _parse_multipart_ingest_input(request: Request) -> tuple[str, list[DocumentItem]]:
    """Parsea formularios multipart y extrae namespace + archivos."""
    try:
        form = await request.form()
    except (RuntimeError, AssertionError) as error:
        raise IngestionError(
            "python-multipart is required to ingest files. Install python-multipart."
        ) from error

    namespace_value = form.get("namespace", "default")
    namespace = str(namespace_value).strip() or "default"
    uploaded_files = [
        item for item in form.getlist("files") if isinstance(item, StarletteUploadFile)
    ]
    documents = await _files_to_documents(uploaded_files)
    return namespace, documents


async def _files_to_documents(files: list[UploadFile]) -> list[DocumentItem]:
    """Convierte archivos subidos en `DocumentItem` listos para ingestión."""
    if not files:
        raise IngestionError("No files were provided for ingestion.")

    documents: list[DocumentItem] = []
    for file in files:
        filename = file.filename or "uploaded-document"
        try:
            content = await file.read()
            if len(content) > MAX_UPLOAD_FILE_SIZE_BYTES:
                raise IngestionError(
                    f"File '{filename}' exceeds max allowed size of "
                    f"{MAX_UPLOAD_FILE_SIZE_BYTES // (1024 * 1024)} MB."
                )
            text = load_uploaded_document(filename=filename, content=content)
        except (RuntimeError, UnicodeDecodeError, ValueError, json.JSONDecodeError) as error:
            raise IngestionError(
                f"Failed to parse file '{filename}': {error}"
            ) from error
        finally:
            await file.close()

        if not text.strip():
            continue

        stem = Path(filename).stem.strip()
        documents.append(
            DocumentItem(
                id=stem or None,
                text=text,
                source=filename,
                metadata={"file_name": filename},
            )
        )

    if not documents:
        raise IngestionError("No non-empty content could be extracted from provided files.")
    return documents
