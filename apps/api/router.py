"""Top-level HTTP router composition."""

from fastapi import APIRouter

from converter.router import router as converter_router

api_router = APIRouter(prefix="/api")
api_router.include_router(converter_router)
