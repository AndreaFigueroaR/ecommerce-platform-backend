import logging
import time
import structlog
from fastapi import FastAPI, Request
from app.core.config import settings


def setup_logging():
    """Configura structlog para emitir logs estructurados en JSON."""
    processors = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.dict_tracebacks,
    ]
    if settings.ENVIRONMENT == "development":
        processors.append(structlog.dev.ConsoleRenderer())
    else:
        processors.append(structlog.processors.JSONRenderer())
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=False,
    )
    return structlog.get_logger()


# TODO: Instancia global para importar en services/controllers (si agrego logs de negocio)
log = setup_logging()


def register_logging_middleware(app: FastAPI):
    """Registra el middleware de logs de acceso estructurados en la app."""

    @app.middleware("http")
    async def logging_middleware(request: Request, call_next):
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(
            method=request.method,
            path=request.url.path,
            client_ip=request.client.host if request.client else "unknown",
        )
        start_time = time.time()
        response = await call_next(request)
        process_time_ms = round((time.time() - start_time) * 1000, 2)
        log.info(
            "request_completed",
            status_code=response.status_code,
            process_time_ms=process_time_ms,
        )
        return response
