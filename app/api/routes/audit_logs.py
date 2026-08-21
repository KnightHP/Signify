from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import db_session
from app.api.exceptions import service_exception_to_http_exception
from app.schemas.audit_log import AuditLogCreate, AuditLogRead
from app.services.audit_log import AuditLogService
from app.services.exceptions import ServiceError


router = APIRouter(prefix="/audit-logs", tags=["audit-logs"])


@router.get("", response_model=list[AuditLogRead])
def list_audit_logs(offset: int = 0, limit: int = 100, session: Session = Depends(db_session)) -> list[AuditLogRead]:
    service = AuditLogService(session)
    return service.list_logs(offset=offset, limit=limit)


@router.get("/transaction/{transaction_id}", response_model=list[AuditLogRead])
def list_by_transaction(transaction_id: UUID, offset: int = 0, limit: int = 100, session: Session = Depends(db_session)) -> list[AuditLogRead]:
    service = AuditLogService(session)
    return service.list_by_transaction_id(transaction_id, offset=offset, limit=limit)


@router.post("", response_model=AuditLogRead, status_code=status.HTTP_201_CREATED)
def create_audit_log(payload: AuditLogCreate, session: Session = Depends(db_session)) -> AuditLogRead:
    service = AuditLogService(session)
    try:
        return service.create_log(payload.model_dump(exclude_none=True))
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc
