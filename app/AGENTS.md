# AGENTS.md

## Función de esta carpeta
`app/` contiene el código principal de la aplicación FastAPI.

Debe agrupar toda la lógica ejecutable del proyecto, organizada por capas y submódulos. Es el núcleo del sistema.

## Archivos y subcarpetas esperadas
- `main.py`: punto de entrada de FastAPI.
- `api/`: routers, dependencias HTTP y definición de endpoints.
- `core/`: configuración, logging y excepciones compartidas.
- `schemas/`: modelos Pydantic para requests y responses.
- `services/`: casos de uso y orquestación de negocio.
- `rag/`: componentes del pipeline RAG.
- `domain/`: modelos internos y enums del dominio.
- `utils/`: helpers reutilizables y sin lógica de negocio compleja.

## Reglas
- Mantener la separación de responsabilidades.
- Cualquier nueva funcionalidad debe ubicarse en la subcarpeta adecuada.
- No centralizar el comportamiento en `main.py`.
