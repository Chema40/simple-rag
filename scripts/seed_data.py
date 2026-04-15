import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.core.config import Settings, get_settings
from app.rag.chunker import TextChunker
from app.rag.embedder import HashEmbedder
from app.rag.retriever import Retriever
from app.rag.vector_store import ChromaVectorStore, InMemoryVectorStore, VectorStore
from app.schemas.documents import DocumentItem
from app.services.ingestion_service import IngestionService

DEFAULT_NAMESPACE = "default"

SEED_DOCUMENTS = [
    DocumentItem(
        id="hr-vacations",
        source="manual_hr",
        text=(
            "Politica de vacaciones 2026. Cada empleado tiene 23 dias laborables "
            "de vacaciones al ano. Las solicitudes deben hacerse con al menos 7 dias "
            "de antelacion y requieren aprobacion del manager."
        ),
        metadata={"topic": "vacaciones"},
    ),
    DocumentItem(
        id="it-access",
        source="manual_it",
        text=(
            "Acceso remoto y seguridad. El acceso VPN requiere autenticacion "
            "multifactor. Las contrasenas deben rotarse cada 90 dias. No se permite "
            "compartir credenciales entre empleados."
        ),
        metadata={"topic": "seguridad"},
    ),
    DocumentItem(
        id="office-hours",
        source="manual_ops",
        text=(
            "Horario de oficina. El horario flexible permite entrada entre 8:00 y "
            "10:00. La jornada estandar es de 8 horas con pausa de comida de 1 hora."
        ),
        metadata={"topic": "horario"},
    ),
]


def build_script_vector_store(
    settings: Settings,
    *,
    persist_directory: Path | None = None,
    collection_name: str | None = None,
) -> VectorStore:
    """Construye vector store para scripts con fallback a memoria."""
    target_directory = persist_directory or settings.vector_store_dir
    target_collection = collection_name or settings.vector_store_collection
    try:
        return ChromaVectorStore(
            persist_directory=target_directory,
            collection_name=target_collection,
        )
    except RuntimeError:
        return InMemoryVectorStore()


def main(namespace: str = DEFAULT_NAMESPACE) -> None:
    """Ingesta documentos seed en el namespace indicado."""
    settings = get_settings()
    chunker = TextChunker(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    retriever = Retriever(
        embedder=HashEmbedder(),
        vector_store=build_script_vector_store(settings),
    )
    ingestion_service = IngestionService(chunker=chunker, retriever=retriever)
    result = ingestion_service.ingest(documents=SEED_DOCUMENTS, namespace=namespace)
    print(
        f"[seed_data] namespace={result.namespace} "
        f"documents={result.ingested_documents} chunks={result.created_chunks}"
    )


if __name__ == "__main__":
    main()
