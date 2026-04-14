# AGENTS.md

## Función de esta carpeta
`tests/services/` contiene pruebas unitarias o de integración ligera sobre la capa de servicios.

## Archivos esperados
- `test_ingestion_service.py`
- `test_retrieval_service.py`
- `test_agent_service.py`
- `test_evaluation_service.py`

## Reglas por archivo
### `test_ingestion_service.py`
- Validar orquestación de chunking, embeddings y persistencia.

### `test_retrieval_service.py`
- Validar recuperación consistente y tratamiento de resultados.

### `test_agent_service.py`
- Validar decisiones de uso de RAG, reintento y suficiencia de contexto.

### `test_evaluation_service.py`
- Validar agregación de métricas y ejecución del dataset.

## Reglas generales
- Probar comportamiento, no implementación interna trivial.
- Usar doubles o mocks para aislar dependencias externas.
