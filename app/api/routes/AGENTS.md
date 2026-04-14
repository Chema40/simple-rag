# AGENTS.md

## Función de esta carpeta
`app/api/routes/` contiene los archivos de endpoints organizados por responsabilidad.

Cada archivo define un router concreto y debe ser pequeño, legible y enfocado a un conjunto mínimo de rutas.

## Archivos esperados
- `health.py`: endpoint `GET /health`.
- `ingest.py`: endpoint `POST /ingest`.
- `ask.py`: endpoint `POST /ask`.

## Reglas por archivo
### `health.py`
- Exponer el estado básico del servicio.
- No depender de lógica compleja.

### `ingest.py`
- Validar entrada de documentos.
- Llamar a `IngestionService`.
- No realizar chunking ni embeddings directamente.

### `ask.py`
- Validar preguntas del usuario.
- Delegar en `AnswerService` o servicio equivalente.
- No implementar la lógica del agente dentro del endpoint.

## Reglas generales
- Los endpoints deben ser delgados.
- Deben devolver modelos de respuesta claros.
- No deben contener prompts ni acceso directo al vector store.
