from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.api.router import api_router
from app.api.routes.pages import router as pages_router
from app.core.config import settings
from app.database.session import init_db


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title=settings.project_name,
    debug=settings.debug,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix=settings.api_v1_prefix)
app.include_router(pages_router)

Path("data/faces").mkdir(parents=True, exist_ok=True)
Path("data/temp").mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory="data"), name="static")
Path("frontend").mkdir(parents=True, exist_ok=True)
app.mount("/ui", StaticFiles(directory="frontend"), name="ui")


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}
