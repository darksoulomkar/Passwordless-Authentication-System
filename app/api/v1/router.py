from fastapi import APIRouter
from app.api.v1.endpoints import auth

router = APIRouter(prefix="/api/v1")

# Include authentication routes
router.include_router(auth.router)

__all__ = ["router"]
