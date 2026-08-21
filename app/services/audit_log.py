from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.repositories.audit_log import AuditLogRepository
from app.services.base import BaseService


class AuditLogService(BaseService):
    def __init__(self, session: Session) -> None:
        super().__init__(session)
        self.repository = AuditLogRepository(session)

    def create_log(self, data: dict) -> AuditLog:
        log = self.repository.create(data)
        self.session.flush()
        return log

    def list_by_transaction_id(self, transaction_id, offset: int = 0, limit: int = 100) -> list[AuditLog]:
        return self.repository.list_by_transaction_id(transaction_id, offset=offset, limit=limit)

    def list_logs(self, offset: int = 0, limit: int = 100) -> list[AuditLog]:
        return self.repository.list(offset=offset, limit=limit)
