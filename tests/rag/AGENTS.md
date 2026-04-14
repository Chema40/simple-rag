# AGENTS.md

## Función de esta carpeta
`tests/rag/` contiene pruebas específicas de los componentes técnicos del pipeline RAG.

## Archivos esperados
- `test_chunker.py`: validación del chunking.
- `test_retriever.py`: validación de la recuperación.

## Reglas por archivo
### `test_chunker.py`
- Verificar número de chunks, estabilidad y overlap.

### `test_retriever.py`
- Verificar que las consultas relevantes devuelvan resultados coherentes.

## Reglas generales
- Mantener estas pruebas pequeñas y deterministas.
