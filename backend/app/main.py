import os

from fastapi import FastAPI
from fastapi.openapi.docs import get_swagger_ui_html
from starlette.responses import RedirectResponse, HTMLResponse
from starlette.staticfiles import StaticFiles

from backend.app.config import settings
from backend.app.lifespan import lifespan
from backend.app.routes import router

description = f'''
**Build from:** {os.getenv('BUILD_TIME', "unknown")} rev. {os.getenv("CI_COMMIT_SHORT_SHA", "unknown")}.
'''
app = FastAPI(lifespan=lifespan, title="Mail2Knowledge backend")

app.include_router(router)


@app.get("/")
async def root():
    response = RedirectResponse(url="/docs.html")
    return response
