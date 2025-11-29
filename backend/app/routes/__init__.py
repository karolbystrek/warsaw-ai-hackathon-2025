from fastapi import APIRouter

from . import healthcheck, mails, chat

router = APIRouter()

router.include_router(healthcheck.router)
router.include_router(mails.router)
router.include_router(chat.router, prefix="/api")  # Chat będzie pod /api/chat
