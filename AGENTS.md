# AGENTS.md

## Propósito
Este proyecto implementa una API en **Python + FastAPI** para una prueba técnica de asistente conversacional con **RAG**, una **lógica sencilla de agente** y una **evaluación básica de resultados**.

Este archivo define reglas globales para desarrollar con Codex o cualquier agente de código. Prioriza una solución **simple, limpia, testeable, reusable y fácil de defender técnicamente**.

---

## Objetivos de arquitectura
- Mantener una arquitectura modular basada en responsabilidades claras.
- Favorecer código legible y explícito frente a automatismos opacos.
- Separar estrictamente:
  - capa HTTP
  - capa de negocio
  - capa RAG
  - configuración
  - utilidades
  - evaluación
  - tests
- Minimizar acoplamiento entre servicios.
- Diseñar para poder cambiar proveedor de embeddings, LLM o vector store con bajo impacto.

---

## Principios de implementación

### 1. FastAPI primero
- La API debe construirse con **FastAPI**.
- Los endpoints deben ser delgados.
- Las rutas no deben contener lógica de negocio compleja.
- Toda validación estructural de entrada y salida debe pasar por **Pydantic**.

### 2. Código limpio
- Usar nombres explícitos y consistentes.
- Mantener funciones cortas y con una única responsabilidad.
- Evitar duplicación de lógica.
- Favorecer composición frente a clases monolíticas.
- No mezclar acceso a infraestructura con decisiones funcionales.
- No introducir abstracciones innecesarias si no aportan claridad.

### 3. Reutilización
- La lógica compartida debe vivir en servicios, componentes RAG o utilidades, no en endpoints.
- Los prompts deben centralizarse.
- La generación de IDs, limpieza de texto y carga de archivos debe estar desacoplada.
- Los adaptadores de LLM/embeddings/vector store deben tener interfaces simples y sustituibles.

### 4. Testabilidad
- Todo servicio importante debe poder probarse de forma aislada.
- Permitir inyección de dependencias cuando aporte valor.
- Evitar dependencias ocultas y estados globales difíciles de mockear.
- Diseñar para que `pytest` pueda cubrir API, servicios y RAG por separado.

### 5. Robustez mínima
- Manejar errores esperables con excepciones claras.
- No ocultar fallos silenciosamente.
- Añadir logging útil, sin ruido excesivo.
- Si no hay contexto suficiente para responder con RAG, devolver una respuesta honesta y controlada.

---

## Endpoints obligatorios
Implementar y mantener:
- `GET /health`
- `POST /ingest`
- `POST /ask`

### Reglas
- `GET /health`: devuelve estado simple y predecible.
- `POST /ingest`: recibe documentos, los trocea, genera embeddings y los persiste.
- `POST /ask`: decide si usar RAG, recupera contexto, puede reformular la consulta y genera respuesta final.

---

## Reglas de diseño por capas

### Capa API
Responsable de:
- recibir requests
- validar entrada
- invocar servicios
- serializar respuestas

No debe:
- contener chunking
- llamar directamente al vector store
- construir prompts complejos
- implementar heurísticas del agente

### Capa services
Responsable de:
- orquestar casos de uso
- coordinar RAG, agente y LLM
- encapsular reglas de negocio

### Capa rag
Responsable de:
- chunking
- embeddings
- persistencia vectorial
- recuperación semántica
- prompts específicos de recuperación y respuesta con contexto

### Capa core
Responsable de:
- configuración
- logging
- excepciones comunes

### Capa tests
Responsable de:
- validar contratos HTTP
- validar comportamiento del agente
- validar el pipeline de ingestión y recuperación

---

## Estándares de código
- Python 3.11+ recomendado.
- Tipado en funciones públicas.
- Docstrings breves donde aporten claridad.
- Evitar comentarios obvios.
- Ordenar imports y mantener consistencia de estilo.
- Preferir `pathlib` frente a concatenación manual de rutas.
- No usar variables de una sola letra salvo casos triviales.

---

## Convenciones de naming
- Archivos en `snake_case`.
- Clases en `PascalCase`.
- Funciones y variables en `snake_case`.
- Modelos Pydantic con sufijos como `Request`, `Response`, `Item`.
- Servicios con sufijo `Service`.

---

## Dependencias preferidas
Priorizar estas librerías salvo motivo justificado:
- `fastapi`
- `uvicorn`
- `pydantic`
- `pydantic-settings`
- `pytest`
- `httpx`
- `faiss-cpu` o `chromadb`
- `openai` o proveedor configurable
- `python-dotenv`

Evitar meter frameworks de agentes pesados si una lógica simple y clara resuelve el requisito.

---

## Estrategia RAG recomendada
- Chunking simple con solapamiento moderado.
- Embeddings desacoplados de la implementación concreta.
- Vector store persistente local para facilitar evaluación y demos.
- Recuperación top-k configurable.
- Validación mínima de suficiencia de contexto antes de responder.

---

## Estrategia de agente recomendada
Implementar una lógica sencilla y explícita:
1. decidir si la pregunta requiere RAG
2. recuperar contexto
3. validar si el contexto es suficiente
4. reformular la query si procede
5. reintentar una sola vez
6. responder con contexto o devolver insuficiencia de información

No usar grafos complejos ni frameworks pesados salvo que exista una razón real y documentada.

---

## Evaluación
Debe existir un mecanismo mínimo para evaluar:
- relevancia
- groundedness
- comportamiento cuando no hay contexto suficiente

La evaluación puede vivir en scripts o servicios específicos y debe ser reproducible.

---

## README
El proyecto debe incluir un README claro con:
- objetivo
- arquitectura
- estructura de carpetas
- instalación
- variables de entorno
- ejecución de la API
- ejemplos de uso
- tests
- evaluación
- decisiones técnicas
- limitaciones
- mejoras futuras

---

## Qué debe hacer Codex al modificar este proyecto
- Respetar la separación de responsabilidades.
- No mover lógica de negocio a los endpoints.
- No duplicar estructuras ya existentes.
- Añadir tests cuando introduzca lógica relevante.
- Reutilizar servicios y utilidades antes de crear nuevas capas.
- Mantener compatibilidad con la estructura de carpetas definida.
- Actualizar README o documentación si cambia el comportamiento visible.

---

## Qué debe evitar Codex
- Crear archivos innecesarios.
- Introducir sobreingeniería.
- Acoplar el proyecto a un único proveedor si puede evitarse.
- Mezclar modelos de entrada HTTP con modelos internos de dominio cuando complique la evolución.
- Escribir funciones demasiado largas o con múltiples responsabilidades.
- Resolver todo dentro de `main.py`.
