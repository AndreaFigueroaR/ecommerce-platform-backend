from fastapi import APIRouter

api_router = APIRouter()

@api_router.get("/")
def read_root():
    return {"Hello": "World"}

@api_router.get("/health")
def health_check():
    return {
        "status": "ok",
        "environment": settings.ENVIRONMENT,
    }
