from fastapi import APIRouter

from backend.app.routes import

router = APIRouter()

router.include_router(users.router)
