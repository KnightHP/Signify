from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.schemas.common import ORMBaseSchema, TimestampedReadSchema


class AssetBase(ORMBaseSchema):
    sku: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=255)
    category: str = Field(min_length=1, max_length=128)
    description: str | None = None
    model_number: str | None = Field(default=None, max_length=128)
    is_active: bool = True
    checkout_limit_days: int = Field(default=1, ge=1)


class AssetCreate(AssetBase):
    pass


class AssetUpdate(ORMBaseSchema):
    sku: str | None = Field(default=None, min_length=1, max_length=64)
    name: str | None = Field(default=None, min_length=1, max_length=255)
    category: str | None = Field(default=None, min_length=1, max_length=128)
    description: str | None = None
    model_number: str | None = Field(default=None, max_length=128)
    is_active: bool | None = None
    checkout_limit_days: int | None = Field(default=None, ge=1)


class AssetRead(AssetBase, TimestampedReadSchema):
    id: UUID
    created_at: datetime
    updated_at: datetime
