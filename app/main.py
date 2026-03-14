from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.routing.router import api_router
from app.core.database import Base, engine
from app.domain.product import Product  # noqa: F401
from app.domain.cart_item import CartItem  # noqa: F401

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(
    title="E-Commerce Platform API",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(api_router)
