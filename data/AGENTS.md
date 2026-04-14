# AGENTS.md

## Función de esta carpeta
`data/` contiene datos locales necesarios para desarrollo, pruebas manuales, persistencia local y evaluación.

## Subcarpetas esperadas
- `raw/`: documentos originales de entrada.
- `processed/`: artefactos intermedios si se generan.
- `vector_store/`: persistencia local del índice o base vectorial.
- `eval/`: dataset y resultados de evaluación.

## Reglas
- No mezclar aquí código fuente.
- Mantener separación clara entre datos originales, procesados y evaluaciones.
- Evitar subir secretos o datos sensibles.
