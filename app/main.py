import logging

from fastapi import FastAPI

from app.api.routes.ask import router as ask_router
from app.api.routes.health import router as health_router
from app.api.routes.ingest import router as ingest_router
from app.core.config import get_settings
from app.core.logging import configure_logging

settings = get_settings()
configure_logging(settings.app_log_level)
logger = logging.getLogger(__name__)

app = FastAPI(title=settings.app_name)
app.include_router(health_router)
app.include_router(ingest_router)
app.include_router(ask_router)


@app.on_event("startup")
def on_startup() -> None:
    logger.info("Starting service '%s' in env '%s'", settings.app_name, settings.app_env)
