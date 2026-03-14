from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.controllers.router import api_router
from app.core.database import Base, engine
from app.errors.handlers import register_error_handlers
from app.errors.openapi import custom_openapi
from app.core.logger import register_logging_middleware

APP_TITLE = "E-Commerce Platform API"
APP_VERSION = "0.1.0"


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=APP_TITLE,
    version=APP_VERSION,
    lifespan=lifespan,
)

# middlewares
register_error_handlers(app)
register_logging_middleware(app)

custom_openapi(app)
app.include_router(api_router)
