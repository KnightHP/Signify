from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.repositories.base import BaseRepository


class TransactionRepository(BaseRepository[Transaction]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Transaction)

    def get_by_transaction_number(self, transaction_number: str) -> Transaction | None:
        return self.get_by_field("transaction_number", transaction_number)

    def list_by_employee_id(self, employee_id, offset: int = 0, limit: int = 100) -> list[Transaction]:
        return list(
            self.session.query(Transaction)
            .filter(Transaction.employee_id == employee_id)
            .offset(offset)
            .limit(limit)
            .all()
        )
