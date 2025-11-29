import os

from fastapi import FastAPI
from fastapi.openapi.docs import get_swagger_ui_html
from starlette.responses import RedirectResponse, HTMLResponse
from starlette.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import redis.asyncio as redis
from rq import Worker, Queue

from .config import settings
from .lifespan import lifespan
from .routes import router

app = FastAPI(lifespan=lifespan, title="Mail2Knowledge backend")

app.include_router(router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    response = RedirectResponse(url="/docs.html")
    return response


