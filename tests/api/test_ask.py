from app.api.deps import get_answer_service
from app.core.exceptions import AppConfigurationError
from app.domain.enums import ContextStatus, RagDecision, ResponseType
from app.domain.models import AnswerResult, RetrievedChunk
from app.main import app


class _OkAnswerService:
    def answer(self, question: str, namespace: str, top_k: int | None):
        del question, namespace, top_k
        return AnswerResult(
            answer="Respuesta desde test",
            decision=RagDecision.USE_RAG,
            context_status=ContextStatus.SUFFICIENT,
            response_type=ResponseType.GROUNDED,
            rewritten_query="consulta reescrita",
            sources=[
                RetrievedChunk(
                    chunk_id="chunk-1",
                    document_id="doc-1",
                    text="Contexto relevante",
                    score=0.9,
                    metadata={"source": "unit-test"},
                )
            ],
        )


class _ValueErrorAnswerService:
    def answer(self, question: str, namespace: str, top_k: int | None):
        del question, namespace, top_k
        raise ValueError("invalid question")


def test_ask_returns_response_payload(client):
    app.dependency_overrides[get_answer_service] = lambda: _OkAnswerService()
    body = {"question": "Que dice el documento?", "namespace": "default", "top_k": 3}

    response = client.post("/ask", json=body)

    assert response.status_code == 200
    payload = response.json()
    assert payload["answer"] == "Respuesta desde test"
    assert payload["used_rag"] is True
    assert payload["context_sufficient"] is True
    assert payload["rewritten_query"] == "consulta reescrita"
    assert len(payload["sources"]) == 1
    assert payload["sources"][0]["chunk_id"] == "chunk-1"


def test_ask_maps_value_error_to_http_400(client):
    app.dependency_overrides[get_answer_service] = lambda: _ValueErrorAnswerService()
    response = client.post("/ask", json={"question": "x"})

    assert response.status_code == 400
    assert response.json()["detail"] == "invalid question"


def test_ask_validates_request_body(client):
    app.dependency_overrides[get_answer_service] = lambda: _OkAnswerService()
    response = client.post("/ask", json={"question": "", "top_k": 2})
    assert response.status_code == 422


def test_ask_returns_controlled_error_on_runtime_misconfiguration(client):
    def _raise_config_error():
        raise AppConfigurationError("Missing required OPENAI_API_KEY.")

    app.dependency_overrides[get_answer_service] = _raise_config_error

    response = client.post("/ask", json={"question": "x"})

    assert response.status_code == 500
    assert response.json()["detail"] == "Missing required OPENAI_API_KEY."
