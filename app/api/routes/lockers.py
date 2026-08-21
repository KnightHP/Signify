from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import db_session
from app.api.exceptions import service_exception_to_http_exception
from app.schemas.locker import LockerCreate, LockerRead, LockerUpdate
from app.services.exceptions import ServiceError
from app.services.locker import LockerService


router = APIRouter(prefix="/lockers", tags=["lockers"])


@router.get("", response_model=list[LockerRead])
def list_lockers(offset: int = 0, limit: int = 100, session: Session = Depends(db_session)) -> list[LockerRead]:
    service = LockerService(session)
    return service.list_lockers(offset=offset, limit=limit)


@router.get("/{locker_id}", response_model=LockerRead)
def get_locker(locker_id: UUID, session: Session = Depends(db_session)) -> LockerRead:
    service = LockerService(session)
    try:
        return service.get_locker(locker_id)
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc


@router.post("", response_model=LockerRead, status_code=status.HTTP_201_CREATED)
def create_locker(locker_in: LockerCreate, session: Session = Depends(db_session)) -> LockerRead:
    service = LockerService(session)
    try:
        return service.create_locker(locker_in.model_dump(exclude_none=True, exclude={"id", "created_at", "updated_at"}))
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc


@router.put("/{locker_id}", response_model=LockerRead)
def update_locker(locker_id: UUID, locker_in: LockerUpdate, session: Session = Depends(db_session)) -> LockerRead:
    service = LockerService(session)
    try:
        return service.update_locker(locker_id, locker_in.model_dump(exclude_none=True, exclude={"id", "created_at", "updated_at"}))
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc
