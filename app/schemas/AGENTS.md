# AGENTS.md

## Función de esta carpeta
`app/schemas/` contiene modelos Pydantic de entrada y salida de la API, y si conviene, algunos modelos serializables auxiliares.

## Archivos esperados
- `health.py`: modelos de respuesta de salud.
- `ingest.py`: request/response de ingestión.
- `ask.py`: request/response de preguntas.
- `documents.py`: modelos compartidos de documentos y chunks serializables.
- `evaluation.py`: modelos para evaluación y resultados.

## Reglas por archivo
### `health.py`
- Modelos simples, normalmente una respuesta con estado.

### `ingest.py`
- Debe definir cómo entran los documentos y cómo se reporta la ingestión.

### `ask.py`
- Debe definir la entrada de preguntas y la salida del asistente.
- Incluir campos útiles como fuentes, uso de RAG o suficiencia de contexto si procede.

### `documents.py`
- Modelos reutilizables para documentos, chunks o metadatos serializables.

### `evaluation.py`
- Modelos relacionados con datasets de evaluación o resultados agregados.

## Reglas generales
- Los schemas deben describir contratos HTTP claros.
- No incluir lógica de negocio.
- Mantener nombres consistentes con `Request` y `Response` cuando aplique.
