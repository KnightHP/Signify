from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse


ROOT_DIR = Path(__file__).resolve().parents[3]
FRONTEND_DIR = ROOT_DIR / "frontend"


router = APIRouter(tags=["pages"])


def _page(name: str) -> FileResponse:
    return FileResponse(FRONTEND_DIR / name)


@router.get("/", include_in_schema=False)
def landing_page() -> FileResponse:
    return _page("index.html")


@router.get("/kiosk", include_in_schema=False)
def kiosk_page() -> FileResponse:
    return _page("kiosk.html")


@router.get("/register", include_in_schema=False)
def register_page() -> FileResponse:
    return _page("register.html")


@router.get("/admin", include_in_schema=False)
def admin_page() -> FileResponse:
    return _page("admin.html")

