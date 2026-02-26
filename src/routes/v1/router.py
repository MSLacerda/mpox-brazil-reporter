from fastapi import APIRouter
from src.routes.v1 import health
from src.routes.v1 import mpox

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(mpox.router, prefix="/mpox", tags=["mpox"])
