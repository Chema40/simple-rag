# AGENTS.md

## Función de esta carpeta
`tests/` contiene la suite de pruebas automatizadas del proyecto.

Debe cubrir tanto la API como la lógica de negocio y los componentes RAG críticos.

## Archivos y subcarpetas esperadas
- `conftest.py`: fixtures compartidas.
- `api/`: tests de endpoints.
- `services/`: tests de servicios.
- `rag/`: tests de chunking y recuperación.

## Reglas
- Usar `pytest`.
- Mantener tests claros y orientados a comportamiento.
- Priorizar pruebas sobre servicios y rutas críticas.
