import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes.ask import router as ask_router
from app.api.routes.health import router as health_router
from app.api.routes.ingest import router as ingest_router
from app.core.config import get_settings
from app.core.exceptions import AppConfigurationError
from app.core.logging import configure_logging

settings = get_settings()
configure_logging(settings.app_log_level)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Gestiona eventos de arranque/parada del ciclo de vida de FastAPI."""
    logger.info("Starting service '%s' in env '%s'", settings.app_name, settings.app_env)
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppConfigurationError)
async def handle_app_configuration_error(
    _request: Request, exc: AppConfigurationError
) -> JSONResponse:
    """Traduce errores de configuración interna a respuesta HTTP controlada."""
    return JSONResponse(status_code=500, content={"detail": str(exc)})


app.include_router(health_router)
app.include_router(ingest_router)
app.include_router(ask_router)
