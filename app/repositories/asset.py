from sqlalchemy.orm import Session

from app.models.asset import Asset
from app.repositories.base import BaseRepository


class AssetRepository(BaseRepository[Asset]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Asset)

    def get_by_sku(self, sku: str) -> Asset | None:
        return self.get_by_field("sku", sku)
