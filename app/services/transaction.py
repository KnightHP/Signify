from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.repositories.transaction import TransactionRepository
from app.services.audit_log import AuditLogService
from app.services.base import BaseService
from app.services.employee import EmployeeService
from app.services.exceptions import ConflictError, NotFoundError
from app.services.locker import LockerService


class TransactionService(BaseService):
    def __init__(self, session: Session) -> None:
        super().__init__(session)
        self.repository = TransactionRepository(session)
        self.employee_service = EmployeeService(session)
        self.locker_service = LockerService(session)
        self.audit_log_service = AuditLogService(session)

    def get_transaction(self, transaction_id) -> Transaction:
        transaction = self.repository.get(transaction_id)
        if transaction is None:
            raise NotFoundError("Transaction not found")
        return transaction

    def get_by_transaction_number(self, transaction_number: str) -> Transaction:
        transaction = self.repository.get_by_transaction_number(transaction_number)
        if transaction is None:
            raise NotFoundError("Transaction not found")
        return transaction

    def list_transactions(self, offset: int = 0, limit: int = 100) -> list[Transaction]:
        return self.repository.list(offset=offset, limit=limit)

    def list_by_employee_id(self, employee_id, offset: int = 0, limit: int = 100) -> list[Transaction]:
        return self.repository.list_by_employee_id(employee_id, offset=offset, limit=limit)

    def create_transaction(self, data: dict) -> Transaction:
        if self.repository.get_by_transaction_number(data["transaction_number"]) is not None:
            raise ConflictError("Transaction number already exists")

        self.employee_service.get_employee(data["employee_id"])

        transaction = self.repository.create(data)
        self.session.commit()
        self.session.refresh(transaction)
        return transaction

    def update_transaction_status(self, transaction_id, status: str, fulfilled_at=None) -> Transaction:
        transaction = self.get_transaction(transaction_id)
        transaction = self.repository.update(transaction, {"status": status, "fulfilled_at": fulfilled_at})
        self.session.commit()
        self.session.refresh(transaction)
        return transaction

    def record_audit_log(self, transaction_id, action: str, message: str, employee_id=None, entity_type=None, entity_id=None):
        log = self.audit_log_service.create_log(
            {
                "employee_id": employee_id,
                "transaction_id": transaction_id,
                "action": action,
                "entity_type": entity_type,
                "entity_id": entity_id,
                "message": message,
            }
        )
        self.session.commit()
        self.session.refresh(log)
        return log
