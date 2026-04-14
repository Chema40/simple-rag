from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_ingestion_service
from app.core.exceptions import IngestionError
from app.schemas.ingest import IngestRequest, IngestResponse
from app.services.ingestion_service import IngestionService

router = APIRouter(tags=["ingest"])


@router.post(
    "/ingest",
    response_model=IngestResponse,
    status_code=status.HTTP_200_OK,
)
def ingest_documents(
    request: IngestRequest,
    ingestion_service: IngestionService = Depends(get_ingestion_service),
) -> IngestResponse:
    try:
        result = ingestion_service.ingest(
            documents=request.documents,
            namespace=request.namespace,
        )
    except IngestionError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error

    return IngestResponse(
        status="ok",
        namespace=result.namespace,
        ingested_documents=result.ingested_documents,
        created_chunks=result.created_chunks,
    )
