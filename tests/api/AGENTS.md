# AGENTS.md

## Función de esta carpeta
`tests/api/` contiene pruebas de contrato y comportamiento HTTP de los endpoints FastAPI.

## Archivos esperados
- `test_health.py`: pruebas de `GET /health`.
- `test_ingest.py`: pruebas de `POST /ingest`.
- `test_ask.py`: pruebas de `POST /ask`.

## Reglas por archivo
### `test_health.py`
- Verificar código de estado y payload básico.

### `test_ingest.py`
- Verificar validación de entrada y resultado de ingestión.

### `test_ask.py`
- Verificar respuesta del asistente, uso de RAG y manejo de contexto insuficiente.

## Reglas generales
- Mockear dependencias costosas si es necesario.
- Validar contratos HTTP de forma estable.
