from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import db_session
from app.api.exceptions import service_exception_to_http_exception
from app.schemas.transaction import TransactionCreate, TransactionRead, TransactionStatusUpdate
from app.services.exceptions import ServiceError
from app.services.transaction import TransactionService


router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("", response_model=list[TransactionRead])
def list_transactions(offset: int = 0, limit: int = 100, session: Session = Depends(db_session)) -> list[TransactionRead]:
    service = TransactionService(session)
    return service.list_transactions(offset=offset, limit=limit)


@router.get("/{transaction_id}", response_model=TransactionRead)
def get_transaction(transaction_id: UUID, session: Session = Depends(db_session)) -> TransactionRead:
    service = TransactionService(session)
    try:
        return service.get_transaction(transaction_id)
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc


@router.get("/employee/{employee_id}", response_model=list[TransactionRead])
def list_by_employee(employee_id: UUID, offset: int = 0, limit: int = 100, session: Session = Depends(db_session)) -> list[TransactionRead]:
    service = TransactionService(session)
    return service.list_by_employee_id(employee_id, offset=offset, limit=limit)


@router.post("", response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
def create_transaction(transaction_in: TransactionCreate, session: Session = Depends(db_session)) -> TransactionRead:
    service = TransactionService(session)
    try:
        return service.create_transaction(transaction_in.model_dump(exclude_none=True, exclude={"id", "created_at"}))
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc


@router.patch("/{transaction_id}/status", response_model=TransactionRead)
def update_transaction_status(
    transaction_id: UUID,
    status_in: TransactionStatusUpdate,
    session: Session = Depends(db_session),
) -> TransactionRead:
    service = TransactionService(session)
    try:
        fulfilled_at = status_in.fulfilled_at or datetime.now(timezone.utc)
        return service.update_transaction_status(transaction_id, status_in.status, fulfilled_at=fulfilled_at)
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc
