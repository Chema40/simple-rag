# PT AI Engineer - FastAPI + RAG + Simple Agent

API en FastAPI para una prueba técnica de asistente conversacional con:
- ingestión de documentos
- recuperación semántica (RAG)
- lógica simple y explícita de agente
- evaluación básica reproducible

## Objetivo

Construir una solución simple, desacoplada y testeable que exponga:
- `GET /health`
- `POST /ingest`
- `POST /ask`

La arquitectura separa responsabilidades para poder cambiar proveedor de embeddings/LLM/vector store con bajo impacto.

## Arquitectura

Capas principales:
- `app/api`: capa HTTP (rutas y dependencias)
- `app/services`: casos de uso y orquestación de negocio
- `app/rag`: chunking, embeddings, vector store y retriever
- `app/schemas`: contratos HTTP (Pydantic)
- `app/domain`: modelos internos y enums de decisión
- `app/core`: configuración, logging y excepciones
- `app/utils`: utilidades reutilizables
- `scripts`: operaciones de seed y evaluación
- `tests`: API, servicios y RAG

## Estructura de carpetas

```text
app/
  api/
    deps.py
    routes/
      health.py
      ingest.py
      ask.py
  core/
    config.py
    logging.py
    exceptions.py
  domain/
    models.py
    enums.py
  rag/
    chunker.py
    embedder.py
    vector_store.py
    retriever.py
    prompts.py
  schemas/
    health.py
    ingest.py
    ask.py
    documents.py
    evaluation.py
  services/
    ingestion_service.py
    retrieval_service.py
    llm_service.py
    agent_service.py
    answer_service.py
    evaluation_service.py
  main.py
data/
  raw/
  processed/
  vector_store/
  eval/
    eval_dataset.json
scripts/
  seed_data.py
  run_eval.py
tests/
  api/
  services/
  rag/
  conftest.py
```

## Instalación

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Variables de entorno

1. Copiar:
```bash
cp .env.example .env
```
2. Configurar los valores necesarios.

Variables principales:
- `APP_NAME`, `APP_ENV`, `APP_HOST`, `APP_PORT`, `APP_LOG_LEVEL`
- `OPENAI_API_KEY`, `OPENAI_MODEL`, `EMBEDDING_MODEL`
- `VECTOR_STORE_DIR`, `VECTOR_STORE_COLLECTION`
- `CHUNK_SIZE`, `CHUNK_OVERLAP`, `RETRIEVAL_TOP_K`

Nota:
- Si no hay `OPENAI_API_KEY`, la app usa fallback local (`HashEmbedder` + `RuleBasedClient`) para facilitar desarrollo y tests.

## Ejecución de la API

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Endpoints y ejemplos

### `GET /health`

```bash
curl http://localhost:8000/health
```

### `POST /ingest`

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "namespace": "default",
    "documents": [
      {
        "id": "doc-1",
        "source": "manual",
        "text": "La politica de vacaciones concede 23 dias laborables.",
        "metadata": {"topic": "vacaciones"}
      }
    ]
  }'
```

### `POST /ask`

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Cuantos dias de vacaciones hay?",
    "namespace": "default",
    "top_k": 4
  }'
```

## Lógica de agente (simple)

Flujo de `AnswerService`:
1. Decide si usar RAG (`AgentService.decide_rag_usage`)
2. Recupera contexto
3. Valida suficiencia (`score`/número de chunks)
4. Si no alcanza, reescribe query
5. Reintenta una sola vez
6. Responde grounded o devuelve insuficiencia de contexto

## Tests

Ejecutar toda la suite:

```bash
pytest -q
```

Ejecutar por capa:

```bash
pytest tests/api -q
pytest tests/services -q
pytest tests/rag -q
```

## Evaluación

Dataset:
- `data/eval/eval_dataset.json`

Seed de datos:

```bash
python scripts/seed_data.py
```

Ejecución de evaluación:

```bash
python scripts/run_eval.py
```

Salida esperada:
- métricas agregadas (`avg_relevance`, `avg_groundedness`, `pass_rate`)
- resultados por caso

## Decisiones técnicas

- **FastAPI + Pydantic**: contratos HTTP claros y validación robusta.
- **Endpoints delgados**: toda lógica en `services`.
- **RAG desacoplado**:
  - interfaz de embeddings (`Embedder`)
  - interfaz de vector store (`VectorStore`)
  - implementación persistente (`ChromaVectorStore`) y local (`InMemoryVectorStore`)
- **Fallback local** para desarrollo/testing sin red.
- **Heurísticas explícitas** de agente en vez de frameworks complejos.
- **Testabilidad**: inyección de dependencias y dobles en tests.

## Limitaciones actuales

- Heurísticas de relevancia/groundedness son básicas.
- Chunking por caracteres (simple, no semántico por párrafo).
- Falta autenticación/autorización y límites de rate en la API.
- `startup` usa `@app.on_event`, que FastAPI marca como deprecado frente a `lifespan`.

## Mejoras futuras

- Migrar startup a `lifespan`.
- Añadir observabilidad (trazas/métricas por request).
- Ajustar scoring de suficiencia con calibración sobre dataset real.
- Soportar loaders adicionales (PDF, DOCX) y normalización avanzada.
- Añadir tests de integración end-to-end con fixtures de datos.
