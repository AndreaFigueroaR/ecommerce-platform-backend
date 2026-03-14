from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.routing.router import api_router
from app.core.database import Base, engine
from app.errors.handlers import register_error_handlers
from app.errors.openapi import custom_openapi


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="E-Commerce Platform API",
    version="0.1.0",
    lifespan=lifespan,
)

register_error_handlers(app)
custom_openapi(app)
app.include_router(api_router)
