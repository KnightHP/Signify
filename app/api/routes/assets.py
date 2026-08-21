from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import db_session, require_admin_session
from app.api.exceptions import service_exception_to_http_exception
from app.schemas.asset import AssetCreate, AssetRead, AssetUpdate
from app.services.asset import AssetService
from app.services.exceptions import ServiceError


router = APIRouter(prefix="/assets", tags=["assets"])


@router.get("", response_model=list[AssetRead])
def list_assets(offset: int = 0, limit: int = 100, session: Session = Depends(db_session)) -> list[AssetRead]:
    service = AssetService(session)
    return service.list_assets(offset=offset, limit=limit)


@router.get("/{asset_id}", response_model=AssetRead)
def get_asset(asset_id: UUID, session: Session = Depends(db_session)) -> AssetRead:
    service = AssetService(session)
    try:
        return service.get_asset(asset_id)
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc


@router.post("", response_model=AssetRead, status_code=status.HTTP_201_CREATED)
def create_asset(
    asset_in: AssetCreate,
    session: Session = Depends(db_session),
    _: object = Depends(require_admin_session),
) -> AssetRead:
    service = AssetService(session)
    try:
        return service.create_asset(asset_in.model_dump(exclude_none=True, exclude={"id", "created_at", "updated_at"}))
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc


@router.put("/{asset_id}", response_model=AssetRead)
def update_asset(
    asset_id: UUID,
    asset_in: AssetUpdate,
    session: Session = Depends(db_session),
    _: object = Depends(require_admin_session),
) -> AssetRead:
    service = AssetService(session)
    try:
        return service.update_asset(asset_id, asset_in.model_dump(exclude_none=True, exclude={"id", "created_at", "updated_at"}))
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc
