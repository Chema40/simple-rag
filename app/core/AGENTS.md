# AGENTS.md

## Función de esta carpeta
`app/core/` agrupa piezas transversales compartidas por toda la aplicación.

## Archivos esperados
- `config.py`: configuración global y variables de entorno.
- `logging.py`: configuración de logging.
- `exceptions.py`: excepciones custom del proyecto.

## Reglas por archivo
### `config.py`
- Debe centralizar settings.
- Usar `pydantic-settings` o patrón equivalente.
- Evitar leer variables de entorno dispersas por el proyecto.

### `logging.py`
- Debe ofrecer una configuración clara y mínima.
- El logging debe ser útil para desarrollo y debugging.

### `exceptions.py`
- Debe contener errores de dominio o aplicación reutilizables.
- Evitar excepciones ambiguas o genéricas cuando una específica aporte valor.

## Reglas generales
- Esta carpeta no debe contener lógica de negocio de RAG ni de endpoints.
