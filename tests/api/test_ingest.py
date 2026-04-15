from app.api.deps import get_ingestion_service
from app.core.exceptions import AppConfigurationError, IngestionError
from app.domain.models import IngestionResult
from app.main import app


class _OkIngestionService:
    def ingest(self, documents: list, namespace: str) -> IngestionResult:
        assert documents
        return IngestionResult(
            namespace=namespace,
            ingested_documents=len(documents),
            created_chunks=3,
        )


class _FailingIngestionService:
    def ingest(self, documents: list, namespace: str) -> IngestionResult:
        del documents, namespace
        raise IngestionError("broken ingestion")


def test_ingest_returns_service_result(client):
    app.dependency_overrides[get_ingestion_service] = lambda: _OkIngestionService()
    body = {
        "namespace": "default",
        "documents": [{"text": "Documento de prueba", "source": "unit-test"}],
    }

    response = client.post("/ingest", json=body)

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "namespace": "default",
        "ingested_documents": 1,
        "created_chunks": 3,
    }


def test_ingest_maps_domain_error_to_http_400(client):
    app.dependency_overrides[get_ingestion_service] = lambda: _FailingIngestionService()
    body = {"namespace": "default", "documents": [{"text": "x"}]}

    response = client.post("/ingest", json=body)

    assert response.status_code == 400
    assert response.json()["detail"] == "broken ingestion"


def test_ingest_validates_request_body(client):
    app.dependency_overrides[get_ingestion_service] = lambda: _OkIngestionService()
    response = client.post("/ingest", json={"namespace": "default", "documents": []})
    assert response.status_code == 422


def test_ingest_returns_controlled_error_on_runtime_misconfiguration(client):
    def _raise_config_error():
        raise AppConfigurationError("ChromaDB vector store is unavailable.")

    app.dependency_overrides[get_ingestion_service] = _raise_config_error
    body = {"namespace": "default", "documents": [{"text": "x"}]}

    response = client.post("/ingest", json=body)

    assert response.status_code == 500
    assert response.json()["detail"] == "ChromaDB vector store is unavailable."
