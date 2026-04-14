# AGENTS.md

## Función de esta carpeta
`app/services/` contiene la lógica de negocio y la orquestación de casos de uso.

Es la capa que coordina componentes RAG, agente, LLM y persistencia, sin depender de detalles HTTP.

## Archivos esperados
- `ingestion_service.py`: orquesta ingestión de documentos.
- `retrieval_service.py`: coordina recuperación semántica.
- `llm_service.py`: encapsula llamadas al modelo de lenguaje.
- `agent_service.py`: lógica de decisión sencilla del agente.
- `answer_service.py`: flujo principal para responder preguntas.
- `evaluation_service.py`: ejecución y agregación de evaluación.

## Reglas por archivo
### `ingestion_service.py`
- Debe coordinar chunking, embeddings y persistencia.
- No debe conocer detalles HTTP.

### `retrieval_service.py`
- Debe recibir una query y devolver contexto relevante normalizado.

### `llm_service.py`
- Debe encapsular prompts y llamadas al proveedor.
- Permitir sustituir proveedor con el menor impacto posible.

### `agent_service.py`
- Debe decidir si usar RAG.
- Debe validar suficiencia de contexto.
- Debe poder reformular queries y decidir reintentos.
- Mantener lógica simple y explícita.

### `answer_service.py`
- Debe orquestar el flujo completo de `/ask`.
- Es el mejor sitio para coordinar agente, retrieval y LLM.

### `evaluation_service.py`
- Debe ejecutar el dataset de evaluación y devolver métricas o resultados estructurados.

## Reglas generales
- Mantener esta capa independiente de FastAPI.
- Preferir inyección de dependencias o constructores simples.
- Es la capa prioritaria para tests unitarios.
