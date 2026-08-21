from sqlalchemy.orm import Session

from app.models.asset import Asset
from app.repositories.asset import AssetRepository
from app.services.base import BaseService
from app.services.exceptions import ConflictError, NotFoundError


class AssetService(BaseService):
    def __init__(self, session: Session) -> None:
        super().__init__(session)
        self.repository = AssetRepository(session)

    def get_asset(self, asset_id) -> Asset:
        asset = self.repository.get(asset_id)
        if asset is None:
            raise NotFoundError("Asset not found")
        return asset

    def get_by_sku(self, sku: str) -> Asset:
        asset = self.repository.get_by_sku(sku)
        if asset is None:
            raise NotFoundError("Asset not found")
        return asset

    def list_assets(self, offset: int = 0, limit: int = 100) -> list[Asset]:
        return self.repository.list(offset=offset, limit=limit)

    def create_asset(self, data: dict) -> Asset:
        if self.repository.get_by_sku(data["sku"]) is not None:
            raise ConflictError("Asset SKU already exists")

        asset = self.repository.create(data)
        self.session.commit()
        self.session.refresh(asset)
        return asset

    def update_asset(self, asset_id, data: dict) -> Asset:
        asset = self.get_asset(asset_id)

        if "sku" in data and data["sku"] != asset.sku:
            existing = self.repository.get_by_sku(data["sku"])
            if existing is not None:
                raise ConflictError("Asset SKU already exists")

        asset = self.repository.update(asset, data)
        self.session.commit()
        self.session.refresh(asset)
        return asset
