from fastapi import APIRouter

from . import healthcheck, mails

router = APIRouter()

router.include_router(healthcheck.router)
router.include_router(mails.router)
