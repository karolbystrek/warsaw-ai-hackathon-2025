import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI

from backend.app.config import settings
from backend.app.database import sessionmanager
from backend.app.utils.cert import copy_cert_files

logger = logging.getLogger('uvicorn.error')


@asynccontextmanager
async def lifespan(_app: FastAPI):
    copy_cert_files()
    await sessionmanager.init_db()
    if settings.debug:
        logger.critical("DEBUG MODE IS ON")
        logger.critical("Make sure to not use it on production.")
    yield
    if sessionmanager.engine is not None:
        await sessionmanager.close()
