# AGENTS.md

## Función de esta carpeta
`app/domain/` contiene modelos internos del dominio y tipos compartidos que no están ligados directamente a la capa HTTP.

## Archivos esperados
- `models.py`: dataclasses o modelos internos.
- `enums.py`: enumeraciones de estados o decisiones del dominio.

## Reglas por archivo
### `models.py`
- Definir entidades internas como chunks recuperados, documentos internos o resultados de evaluación.
- Usar estructuras claras y estables.

### `enums.py`
- Definir enums como estados de contexto, decisiones de uso de RAG o tipos de respuesta.

## Reglas generales
- Evitar duplicar aquí modelos HTTP que ya vivan en `schemas/`.
- Esta carpeta debe mejorar claridad del dominio, no añadir complejidad innecesaria.
