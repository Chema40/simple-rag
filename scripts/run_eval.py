import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.core.config import get_settings
from app.rag.chunker import TextChunker
from app.rag.embedder import HashEmbedder
from app.rag.retriever import Retriever
from app.schemas.evaluation import EvaluationCaseItem
from app.services.agent_service import AgentService
from app.services.answer_service import AnswerService
from app.services.evaluation_service import EvaluationService
from app.services.ingestion_service import IngestionService
from app.services.llm_service import LLMService, RuleBasedClient
from app.services.retrieval_service import RetrievalService
from scripts.seed_data import DEFAULT_NAMESPACE, SEED_DOCUMENTS, build_script_vector_store


def _load_eval_cases(dataset_path: Path) -> list[EvaluationCaseItem]:
    """Carga y valida casos de evaluación desde un JSON."""
    payload = json.loads(dataset_path.read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise ValueError("Evaluation dataset must be a JSON list.")
    return [EvaluationCaseItem.model_validate(item) for item in payload]


def main(namespace: str = DEFAULT_NAMESPACE) -> None:
    """Ejecuta evaluación end-to-end sobre el dataset configurado."""
    settings = get_settings()
    dataset_path = settings.eval_data_dir / "eval_dataset.json"
    if not dataset_path.exists():
        raise FileNotFoundError(f"Missing evaluation dataset: {dataset_path}")

    # Keep evaluation storage isolated from runtime storage to avoid
    # Chroma embedding-dimension collisions (e.g. 1536 vs 64).
    eval_vector_store_dir = settings.vector_store_dir / "eval_hash"
    eval_collection_name = f"{settings.vector_store_collection}_eval_hash"
    vector_store = build_script_vector_store(
        settings,
        persist_directory=eval_vector_store_dir,
        collection_name=eval_collection_name,
    )
    retriever = Retriever(
        embedder=HashEmbedder(),
        vector_store=vector_store,
    )
    ingestion_service = IngestionService(
        chunker=TextChunker(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
        ),
        retriever=retriever,
    )
    ingestion_service.ingest(documents=SEED_DOCUMENTS, namespace=namespace)

    retrieval_service = RetrievalService(retriever=retriever)
    llm_service = LLMService(client=RuleBasedClient())
    agent_service = AgentService()
    answer_service = AnswerService(
        retrieval_service=retrieval_service,
        llm_service=llm_service,
        agent_service=agent_service,
        default_top_k=settings.retrieval_top_k,
    )
    evaluation_service = EvaluationService(answer_service=answer_service)

    cases = _load_eval_cases(dataset_path)
    summary = evaluation_service.run(cases=cases, namespace=namespace)
    print("[run_eval] summary")
    print(f"  total_cases: {summary.total_cases}")
    print(f"  avg_relevance: {summary.avg_relevance}")
    print(f"  avg_groundedness: {summary.avg_groundedness}")
    print(f"  pass_rate: {summary.pass_rate}")
    print("  per_case:")
    for result in summary.results:
        print(
            f"    - {result.case_id}: pass={result.passed} "
            f"relevance={result.relevance_score} groundedness={result.groundedness_score} "
            f"had_enough_context={result.had_enough_context}"
        )


if __name__ == "__main__":
    main()
