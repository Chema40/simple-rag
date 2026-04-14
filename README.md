# PT AI Engineer

API base en FastAPI para la prueba técnica de asistente conversacional con RAG.

## Estado actual

Se ha implementado la **Fase 0**:
- configuración centralizada (`app/core/config.py`)
- logging base (`app/core/logging.py`)
- excepciones comunes (`app/core/exceptions.py`)
- app FastAPI inicial (`app/main.py`)
- endpoint `GET /health` (`app/api/routes/health.py`)
- dependencias del proyecto (`requirements.txt`)

## Instalación

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Variables de entorno

Copiar `.env.example` a `.env` y ajustar valores según entorno.

## Ejecución

```bash
uvicorn app.main:app --reload --port 8000
```

## Healthcheck

```bash
curl http://localhost:8000/health
```
