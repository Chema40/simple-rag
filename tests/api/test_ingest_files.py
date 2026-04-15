import importlib.util

import pytest

from app.api.deps import get_ingestion_service
from app.domain.models import IngestionResult
from app.main import app

pytestmark = pytest.mark.skipif(
    importlib.util.find_spec("multipart") is None,
    reason="python-multipart is required for file ingestion endpoint tests",
)


class _OkIngestionService:
    def ingest(self, documents: list, namespace: str) -> IngestionResult:
        assert documents
        return IngestionResult(
            namespace=namespace,
            ingested_documents=len(documents),
            created_chunks=2,
        )


def test_ingest_files_returns_service_result(client):
    app.dependency_overrides[get_ingestion_service] = lambda: _OkIngestionService()

    response = client.post(
        "/ingest",
        data={"namespace": "default"},
        files=[("files", ("manual.txt", b"contenido de prueba", "text/plain"))],
    )

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "namespace": "default",
        "ingested_documents": 1,
        "created_chunks": 2,
    }


def test_ingest_files_returns_400_for_unsupported_extension(client):
    app.dependency_overrides[get_ingestion_service] = lambda: _OkIngestionService()

    response = client.post(
        "/ingest",
        data={"namespace": "default"},
        files=[("files", ("manual.csv", b"col1,col2", "text/csv"))],
    )

    assert response.status_code == 400
    assert "Unsupported file extension: .csv" in response.json()["detail"]


def test_ingest_files_returns_400_for_oversized_file(client):
    app.dependency_overrides[get_ingestion_service] = lambda: _OkIngestionService()
    oversized_content = b"a" * (10 * 1024 * 1024 + 1)

    response = client.post(
        "/ingest",
        data={"namespace": "default"},
        files=[("files", ("huge.txt", oversized_content, "text/plain"))],
    )

    assert response.status_code == 400
    assert "exceeds max allowed size" in response.json()["detail"]
