from pathlib import Path
from types import SimpleNamespace

import pytest

from app.api import deps
from app.core.exceptions import AppConfigurationError
from app.rag.embedder import OpenAIEmbedder
from app.services.llm_service import LLMService


@pytest.fixture()
def clear_deps_cache():
    deps.get_chunker.cache_clear()
    deps.get_embedder.cache_clear()
    deps.get_vector_store.cache_clear()
    deps.get_retriever.cache_clear()
    deps.get_retrieval_service.cache_clear()
    deps.get_ingestion_service.cache_clear()
    deps.get_llm_service.cache_clear()
    deps.get_agent_service.cache_clear()
    deps.get_answer_service.cache_clear()
    yield
    deps.get_chunker.cache_clear()
    deps.get_embedder.cache_clear()
    deps.get_vector_store.cache_clear()
    deps.get_retriever.cache_clear()
    deps.get_retrieval_service.cache_clear()
    deps.get_ingestion_service.cache_clear()
    deps.get_llm_service.cache_clear()
    deps.get_agent_service.cache_clear()
    deps.get_answer_service.cache_clear()


def _settings(openai_api_key: str | None) -> SimpleNamespace:
    return SimpleNamespace(
        app_name="test-app",
        app_env="test",
        app_host="127.0.0.1",
        app_port=8000,
        app_log_level="INFO",
        openai_api_key=openai_api_key,
        openai_model="gpt-4o-mini",
        embedding_model="text-embedding-3-small",
        vector_store_dir=Path("data/vector_store"),
        vector_store_collection="test_collection",
        raw_data_dir=Path("data/raw"),
        processed_data_dir=Path("data/processed"),
        eval_data_dir=Path("data/eval"),
        chunk_size=800,
        chunk_overlap=120,
        retrieval_top_k=4,
    )


def test_get_embedder_raises_without_openai_api_key(monkeypatch, clear_deps_cache):
    monkeypatch.setattr(deps, "get_settings", lambda: _settings(openai_api_key=None))

    with pytest.raises(AppConfigurationError, match="OPENAI_API_KEY"):
        deps.get_embedder()


def test_get_llm_service_raises_without_openai_api_key(monkeypatch, clear_deps_cache):
    monkeypatch.setattr(deps, "get_settings", lambda: _settings(openai_api_key=None))

    with pytest.raises(AppConfigurationError, match="OPENAI_API_KEY"):
        deps.get_llm_service()


def test_get_embedder_creates_openai_embedder(monkeypatch, clear_deps_cache):
    monkeypatch.setattr(deps, "get_settings", lambda: _settings(openai_api_key="test-key"))

    embedder = deps.get_embedder()

    assert isinstance(embedder, OpenAIEmbedder)


def test_get_llm_service_creates_openai_client(monkeypatch, clear_deps_cache):
    monkeypatch.setattr(deps, "get_settings", lambda: _settings(openai_api_key="test-key"))

    service = deps.get_llm_service()

    assert isinstance(service, LLMService)


def test_get_vector_store_raises_when_chroma_unavailable(monkeypatch, clear_deps_cache):
    monkeypatch.setattr(deps, "get_settings", lambda: _settings(openai_api_key="test-key"))

    class _BrokenChroma:
        def __init__(self, persist_directory, collection_name):
            del persist_directory, collection_name
            raise RuntimeError("chromadb package is not installed")

    monkeypatch.setattr(deps, "ChromaVectorStore", _BrokenChroma)

    with pytest.raises(AppConfigurationError, match="ChromaDB"):
        deps.get_vector_store()


def test_get_vector_store_returns_chroma_store(monkeypatch, clear_deps_cache):
    monkeypatch.setattr(deps, "get_settings", lambda: _settings(openai_api_key="test-key"))

    class _FakeChroma:
        def __init__(self, persist_directory, collection_name):
            self.persist_directory = persist_directory
            self.collection_name = collection_name

    monkeypatch.setattr(deps, "ChromaVectorStore", _FakeChroma)

    store = deps.get_vector_store()

    assert isinstance(store, _FakeChroma)
