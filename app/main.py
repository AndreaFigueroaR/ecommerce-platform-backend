from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import settings
from app.core.database import Base, engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: crear tablas (la DB ya está lista gracias al healthcheck de compose)
    Base.metadata.create_all(bind=engine)
    yield
    # Shutdown: aquí se pueden liberar recursos si es necesario


app = FastAPI(
    title="E-Commerce Platform API",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(api_router)

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "environment": settings.ENVIRONMENT,
    }