"""
THE ENTRY POINT. Start the whole app with:

    cd backend
    uvicorn app.main:app --reload --port 8000

Then open http://localhost:8000 (the website) or http://localhost:8000/docs (try the API).
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from . import db
from .api import router
from .middleware import log, setup_middleware

FRONTEND_DIR = db.ROOT / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load the schemes once at start-up, so a missing database is noticed immediately.
    schemes = db.load_schemes()
    log.info("Loaded %d schemes from %s", len(schemes), db.DB_PATH.name)
    log.info("Website: http://localhost:8000   API docs: http://localhost:8000/docs")
    yield


app = FastAPI(
    title="ScholarMatch API",
    description="Finds scholarships a student is eligible for. Nothing the student enters is stored.",
    version="1.0.0",
    lifespan=lifespan,
)

setup_middleware(app)          # middleware.py
app.include_router(router)     # api.py: everything under /api

# Serve the website (frontend folder) at "/". This line must come last,
# otherwise it would catch the /api routes too.
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
