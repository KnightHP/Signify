from sqlalchemy.orm import Session

from app.models.inventory import Inventory
from app.repositories.base import BaseRepository


class InventoryRepository(BaseRepository[Inventory]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Inventory)

    def get_by_asset_id(self, asset_id) -> Inventory | None:
        return self.get_by_field("asset_id", asset_id)
