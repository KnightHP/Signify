from sqlalchemy.orm import Session

from app.models.inventory import Inventory
from app.repositories.inventory import InventoryRepository
from app.services.asset import AssetService
from app.services.base import BaseService
from app.services.exceptions import ConflictError, InsufficientInventoryError, NotFoundError


class InventoryService(BaseService):
    def __init__(self, session: Session) -> None:
        super().__init__(session)
        self.repository = InventoryRepository(session)
        self.asset_service = AssetService(session)

    def get_inventory(self, inventory_id) -> Inventory:
        inventory = self.repository.get(inventory_id)
        if inventory is None:
            raise NotFoundError("Inventory record not found")
        return inventory

    def get_by_asset_id(self, asset_id) -> Inventory:
        inventory = self.repository.get_by_asset_id(asset_id)
        if inventory is None:
            raise NotFoundError("Inventory record not found")
        return inventory

    def list_inventory(self, offset: int = 0, limit: int = 100) -> list[Inventory]:
        return self.repository.list(offset=offset, limit=limit)

    def create_inventory(self, data: dict) -> Inventory:
        self.asset_service.get_asset(data["asset_id"])
        existing = self.repository.get_by_asset_id(data["asset_id"])
        if existing is not None:
            raise ConflictError("Inventory already exists for asset")

        inventory = self.repository.create(data)
        self.session.commit()
        self.session.refresh(inventory)
        return inventory

    def update_inventory(self, inventory_id, data: dict) -> Inventory:
        inventory = self.get_inventory(inventory_id)
        inventory = self.repository.update(inventory, data)
        self.session.commit()
        self.session.refresh(inventory)
        return inventory

    def reserve_quantity(self, asset_id, quantity: int) -> Inventory:
        if quantity <= 0:
            raise ConflictError("Quantity must be greater than zero")

        inventory = self.get_by_asset_id(asset_id)
        if inventory.quantity_available < quantity:
            raise InsufficientInventoryError("Insufficient inventory available")

        inventory.quantity_available -= quantity
        inventory.quantity_reserved += quantity
        self.session.flush()
        return inventory

    def release_reserved_quantity(self, asset_id, quantity: int) -> Inventory:
        if quantity <= 0:
            raise ConflictError("Quantity must be greater than zero")

        inventory = self.get_by_asset_id(asset_id)
        if inventory.quantity_reserved < quantity:
            raise ConflictError("Reserved quantity is smaller than requested release")

        inventory.quantity_reserved -= quantity
        inventory.quantity_available += quantity
        self.session.flush()
        return inventory

    def commit_reservation(self, asset_id, quantity: int) -> Inventory:
        inventory = self.get_by_asset_id(asset_id)
        if inventory.quantity_reserved < quantity:
            raise ConflictError("Reserved quantity is smaller than requested commit")

        inventory.quantity_reserved -= quantity
        inventory.quantity_total -= quantity
        self.session.flush()
        return inventory
