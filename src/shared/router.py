"""App router."""

from fastapi import APIRouter

from ..health.endpoint import router as health_check_router


router = APIRouter()
router.include_router(health_check_router)
