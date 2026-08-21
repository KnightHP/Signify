from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import db_session, require_admin_session
from app.api.exceptions import service_exception_to_http_exception
from app.schemas.inventory import InventoryCreate, InventoryRead, InventoryUpdate
from app.services.exceptions import ServiceError
from app.services.inventory import InventoryService


router = APIRouter(prefix="/inventory", tags=["inventory"])


@router.get("", response_model=list[InventoryRead])
def list_inventory(offset: int = 0, limit: int = 100, session: Session = Depends(db_session)) -> list[InventoryRead]:
    service = InventoryService(session)
    return service.list_inventory(offset=offset, limit=limit)


@router.get("/{inventory_id}", response_model=InventoryRead)
def get_inventory(inventory_id: UUID, session: Session = Depends(db_session)) -> InventoryRead:
    service = InventoryService(session)
    try:
        return service.get_inventory(inventory_id)
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc


@router.get("/asset/{asset_id}", response_model=InventoryRead)
def get_by_asset_id(asset_id: UUID, session: Session = Depends(db_session)) -> InventoryRead:
    service = InventoryService(session)
    try:
        return service.get_by_asset_id(asset_id)
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc


@router.post("", response_model=InventoryRead, status_code=status.HTTP_201_CREATED)
def create_inventory(
    inventory_in: InventoryCreate,
    session: Session = Depends(db_session),
    _: object = Depends(require_admin_session),
) -> InventoryRead:
    service = InventoryService(session)
    try:
        return service.create_inventory(inventory_in.model_dump(exclude_none=True, exclude={"id", "updated_at"}))
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc


@router.put("/{inventory_id}", response_model=InventoryRead)
def update_inventory(
    inventory_id: UUID,
    inventory_in: InventoryUpdate,
    session: Session = Depends(db_session),
    _: object = Depends(require_admin_session),
) -> InventoryRead:
    service = InventoryService(session)
    try:
        return service.update_inventory(inventory_id, inventory_in.model_dump(exclude_none=True, exclude={"id", "created_at", "updated_at"}))
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc
