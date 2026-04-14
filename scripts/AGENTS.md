# AGENTS.md

## Función de esta carpeta
`scripts/` contiene scripts operativos y utilitarios para desarrollo, evaluación o carga inicial de datos.

## Archivos esperados
- `run_eval.py`: ejecuta el dataset de evaluación.
- `seed_data.py`: carga datos de ejemplo o corpus inicial.

## Reglas por archivo
### `run_eval.py`
- Debe invocar la lógica de evaluación de manera reproducible.
- Puede imprimir métricas resumidas.

### `seed_data.py`
- Debe permitir poblar el sistema con datos de prueba de forma controlada.

## Reglas generales
- Los scripts no deben duplicar lógica de negocio; deben llamar a servicios existentes.
- Deben ser seguros de ejecutar varias veces si es posible.
