from fastapi import APIRouter

from app.controllers.cart_controller import cart_router
from app.controllers.product_controller import products_router
from app.core.config import settings

api_router = APIRouter()
api_router.include_router(products_router)
api_router.include_router(cart_router)


@api_router.get("/")
def read_root():
    return {"Hello": "World"}


@api_router.get("/health")
def health_check():
    return {
        "status": "ok",
        "environment": settings.ENVIRONMENT,
    }
