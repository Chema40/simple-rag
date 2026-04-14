# AGENTS.md

## Función de esta carpeta
`app/rag/` contiene los componentes del pipeline RAG.

Debe concentrar la lógica técnica asociada a chunking, embeddings, almacenamiento vectorial, recuperación y prompts específicos basados en contexto.

## Archivos esperados
- `chunker.py`: división de texto en chunks.
- `embedder.py`: generación de embeddings para textos y queries.
- `vector_store.py`: persistencia y búsqueda vectorial.
- `retriever.py`: capa de recuperación semántica sobre embeddings y vector store.
- `prompts.py`: prompts de respuesta con contexto, reescritura y validación si aplica.

## Reglas por archivo
### `chunker.py`
- Debe dividir texto con una estrategia simple, estable y configurable.
- No debe generar embeddings.

### `embedder.py`
- Debe encapsular la creación de embeddings.
- Debe separar embeddings de documentos y de consulta si eso mejora claridad.

### `vector_store.py`
- Debe ocultar detalles de FAISS, Chroma u otro backend.
- Debe ofrecer operaciones simples de alta y búsqueda.

### `retriever.py`
- Debe coordinar embedding de query y búsqueda semántica.
- Debe devolver resultados con formato consistente.

### `prompts.py`
- Debe centralizar cadenas prompt reutilizables.
- Evitar prompts dispersos en servicios o endpoints.

## Reglas generales
- Esta carpeta no debe manejar detalles HTTP.
- Debe ser fácilmente testeable.
- Diseñar para cambiar backend con bajo impacto.
