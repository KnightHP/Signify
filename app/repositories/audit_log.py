from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.repositories.base import BaseRepository


class AuditLogRepository(BaseRepository[AuditLog]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, AuditLog)

    def list_by_transaction_id(self, transaction_id, offset: int = 0, limit: int = 100) -> list[AuditLog]:
        return list(
            self.session.query(AuditLog)
            .filter(AuditLog.transaction_id == transaction_id)
            .offset(offset)
            .limit(limit)
            .all()
        )
