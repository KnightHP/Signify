from fastapi import APIRouter

from app.api.routes.auth import router as auth_router
from app.api.routes.audit_logs import router as audit_logs_router
from app.api.routes.assets import router as assets_router
from app.api.routes.employees import router as employees_router
from app.api.routes.inventory import router as inventory_router
from app.api.routes.lockers import router as lockers_router
from app.api.routes.transactions import router as transactions_router
from app.api.routes.vending import router as vending_router


api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(employees_router)
api_router.include_router(assets_router)
api_router.include_router(inventory_router)
api_router.include_router(lockers_router)
api_router.include_router(transactions_router)
api_router.include_router(audit_logs_router)
api_router.include_router(vending_router)
