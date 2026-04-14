# AGENTS.md

## Función de esta carpeta
`app/api/` contiene la capa HTTP de la aplicación.

Aquí deben vivir los elementos directamente relacionados con FastAPI: routers, dependencias de request y cualquier composición específica de la API.

## Archivos esperados
- `deps.py`: dependencias reutilizables de FastAPI, factories simples y wiring ligero.
- `routes/`: definición separada de endpoints por dominio o caso de uso.

## Reglas
- Esta carpeta no debe contener lógica de negocio compleja.
- Debe delegar en servicios.
- Debe usar `schemas/` para request y response.
- Debe traducir errores internos a respuestas HTTP coherentes.
