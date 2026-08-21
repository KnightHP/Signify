from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.services.asset import AssetService
from app.services.audit_log import AuditLogService
from app.services.base import BaseService
from app.services.employee import EmployeeService
from app.services.exceptions import ConflictError, InsufficientInventoryError
from app.services.inventory import InventoryService
from app.services.locker import LockerService
from app.services.transaction import TransactionService


class VendingService(BaseService):
    def __init__(self, session: Session) -> None:
        super().__init__(session)
        self.employee_service = EmployeeService(session)
        self.asset_service = AssetService(session)
        self.inventory_service = InventoryService(session)
        self.locker_service = LockerService(session)
        self.transaction_service = TransactionService(session)
        self.audit_log_service = AuditLogService(session)

    def process_checkout(self, employee_id: UUID, asset_requests: list[dict]) -> Transaction:
        if not asset_requests:
            raise ConflictError("At least one asset must be requested")

        employee = self.employee_service.get_employee(employee_id)

        normalized_requests: list[dict] = []
        snapshots: list[dict] = []

        try:
            for request in asset_requests:
                asset = self.asset_service.get_asset(request["asset_id"])
                quantity = int(request.get("quantity", 1))
                if quantity <= 0:
                    raise ConflictError("Quantity must be greater than zero")

                inventory = self.inventory_service.reserve_quantity(asset.id, quantity)
                normalized_requests.append({"asset_id": asset.id, "quantity": quantity, "inventory_id": inventory.id})
                snapshots.append(
                    {
                        "asset_id": str(asset.id),
                        "sku": asset.sku,
                        "name": asset.name,
                        "category": asset.category,
                        "quantity": quantity,
                    }
                )

            transaction_number = f"TXN-{uuid4().hex[:12].upper()}"
            transaction = self.transaction_service.repository.create(
                {
                    "transaction_number": transaction_number,
                    "employee_id": employee.id,
                    "status": "reserved",
                    "asset_snapshot": snapshots,
                    "requested_quantity": sum(item["quantity"] for item in normalized_requests),
                    "fulfilled_quantity": 0,
                }
            )

            locker = self.locker_service.assign_available_locker(transaction.id)
            transaction.locker_id = locker.id
            transaction.status = "assigned"
            transaction.fulfilled_at = None

            for item in normalized_requests:
                self.inventory_service.commit_reservation(item["asset_id"], item["quantity"])

            transaction.fulfilled_quantity = transaction.requested_quantity
            transaction.status = "completed"
            transaction.fulfilled_at = datetime.now(timezone.utc)

            self.audit_log_service.create_log(
                {
                    "employee_id": employee.id,
                    "transaction_id": transaction.id,
                    "action": "asset_checkout_completed",
                    "entity_type": "transaction",
                    "entity_id": str(transaction.id),
                    "message": f"Employee {employee.employee_code} completed asset checkout {transaction.transaction_number}",
                }
            )

            self.session.commit()
            self.session.refresh(transaction)
            return transaction
        except Exception:
            self.session.rollback()
            raise
