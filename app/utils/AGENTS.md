# AGENTS.md

## Función de esta carpeta
`app/utils/` contiene utilidades pequeñas, reutilizables y sin lógica de negocio principal.

## Archivos esperados
- `file_loaders.py`: carga de documentos desde formatos soportados.
- `text.py`: limpieza y normalización de texto.
- `ids.py`: generación de identificadores estables.

## Reglas por archivo
### `file_loaders.py`
- Implementar lectura de archivos soportados de manera clara.
- Mantener la API simple.

### `text.py`
- Reunir helpers de procesamiento ligero de texto.
- No mezclar chunking completo aquí si existe `rag/chunker.py`.

### `ids.py`
- Centralizar la creación de IDs de documentos, chunks o ejecuciones si se necesitan.

## Reglas generales
- Si una utilidad crece y se convierte en lógica de negocio, moverla a la carpeta adecuada.
