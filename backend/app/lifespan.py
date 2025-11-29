import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI

from .config import settings
from .database import sessionmanager

logger = logging.getLogger('uvicorn.error')


from .logger import setup_logging

@asynccontextmanager
async def lifespan(_app: FastAPI):
    setup_logging()
    await sessionmanager.init_db()
    if settings.debug:
        logger.critical("DEBUG MODE IS ON")
        logger.critical("Make sure to not use it on production.")
    yield
    if sessionmanager.engine is not None:
        await sessionmanager.close()
