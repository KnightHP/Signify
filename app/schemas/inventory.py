from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.schemas.common import ORMBaseSchema, TimestampedReadSchema


class InventoryBase(ORMBaseSchema):
    asset_id: UUID
    quantity_total: int = Field(ge=0)
    quantity_available: int = Field(ge=0)
    quantity_reserved: int = Field(ge=0)
    reorder_level: int = Field(ge=0)


class InventoryCreate(InventoryBase):
    pass


class InventoryUpdate(ORMBaseSchema):
    quantity_total: int | None = Field(default=None, ge=0)
    quantity_available: int | None = Field(default=None, ge=0)
    quantity_reserved: int | None = Field(default=None, ge=0)
    reorder_level: int | None = Field(default=None, ge=0)


class InventoryRead(InventoryBase):
    id: UUID
    updated_at: datetime
