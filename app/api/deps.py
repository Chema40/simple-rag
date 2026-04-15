from functools import lru_cache

from app.core.config import Settings, get_settings
from app.core.exceptions import AppConfigurationError
from app.rag.chunker import TextChunker
from app.rag.embedder import Embedder, OpenAIEmbedder
from app.rag.retriever import Retriever
from app.rag.vector_store import ChromaVectorStore, VectorStore
from app.services.agent_service import AgentService
from app.services.answer_service import AnswerService
from app.services.ingestion_service import IngestionService
from app.services.llm_service import LLMService, OpenAIChatClient
from app.services.retrieval_service import RetrievalService


def get_app_settings() -> Settings:
    return get_settings()


@lru_cache(maxsize=1)
def get_chunker() -> TextChunker:
    settings = get_settings()
    return TextChunker(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )


def _get_required_openai_api_key(settings: Settings) -> str:
    if settings.openai_api_key:
        return settings.openai_api_key
    raise AppConfigurationError(
        "Missing required OPENAI_API_KEY. Runtime API requires OpenAI for chat and embeddings."
    )


@lru_cache(maxsize=1)
def get_embedder() -> Embedder:
    settings = get_settings()
    api_key = _get_required_openai_api_key(settings)
    try:
        return OpenAIEmbedder(
            api_key=api_key,
            model=settings.embedding_model,
        )
    except RuntimeError as error:
        raise AppConfigurationError(
            "OpenAI embedder is unavailable. Ensure the 'openai' package is installed."
        ) from error


@lru_cache(maxsize=1)
def get_vector_store() -> VectorStore:
    settings = get_settings()
    try:
        return ChromaVectorStore(
            persist_directory=settings.vector_store_dir,
            collection_name=settings.vector_store_collection,
        )
    except RuntimeError as error:
        raise AppConfigurationError(
            "ChromaDB vector store is unavailable. Ensure the 'chromadb' package is installed."
        ) from error


@lru_cache(maxsize=1)
def get_retriever() -> Retriever:
    return Retriever(
        embedder=get_embedder(),
        vector_store=get_vector_store(),
    )


@lru_cache(maxsize=1)
def get_retrieval_service() -> RetrievalService:
    return RetrievalService(retriever=get_retriever())


@lru_cache(maxsize=1)
def get_ingestion_service() -> IngestionService:
    return IngestionService(
        chunker=get_chunker(),
        retriever=get_retriever(),
    )


@lru_cache(maxsize=1)
def get_llm_service() -> LLMService:
    settings = get_settings()
    api_key = _get_required_openai_api_key(settings)
    try:
        client = OpenAIChatClient(
            api_key=api_key,
            model=settings.openai_model,
        )
    except RuntimeError as error:
        raise AppConfigurationError(
            "OpenAI chat client is unavailable. Ensure the 'openai' package is installed."
        ) from error
    return LLMService(client=client)


@lru_cache(maxsize=1)
def get_agent_service() -> AgentService:
    return AgentService()


@lru_cache(maxsize=1)
def get_answer_service() -> AnswerService:
    settings = get_settings()
    return AnswerService(
        retrieval_service=get_retrieval_service(),
        llm_service=get_llm_service(),
        agent_service=get_agent_service(),
        default_top_k=settings.retrieval_top_k,
    )
