from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.routing.router import api_router
from app.core.database import Base, engine
from app.domain.product import Product  # noqa: F401
from app.domain.cart_item import CartItem  # noqa: F401

RFC7807_CONTENT_TYPE = "application/problem+json"


def problem_response(status: int, title: str, detail: str, instance: str) -> JSONResponse:
    """Construye una respuesta JSON compatible con RFC 7807."""
    return JSONResponse(
        status_code=status,
        content={
            "type": "about:blank",
            "title": title,
            "status": status,
            "detail": detail,
            "instance": instance,
        },
        headers={"Content-Type": RFC7807_CONTENT_TYPE},
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="E-Commerce Platform API",
    version="0.1.0",
    lifespan=lifespan,
)


# ── Exception Handlers (RFC 7807) ──


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return problem_response(
        status=400,
        title="Bad Request",
        detail=str(exc),
        instance=request.url.path,
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return problem_response(
        status=exc.status_code,
        title=exc.detail if isinstance(exc.detail, str) else "Error",
        detail=exc.detail if isinstance(exc.detail, str) else str(exc.detail),
        instance=request.url.path,
    )


@app.middleware("http")
async def catch_unhandled_exceptions(request: Request, call_next):
    try:
        return await call_next(request)
    except Exception:
        return problem_response(
            status=500,
            title="Internal Server Error",
            detail="An unexpected error occurred.",
            instance=request.url.path,
        )


# ── Routers ──

app.include_router(api_router)
