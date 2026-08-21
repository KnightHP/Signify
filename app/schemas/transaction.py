from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.schemas.common import ORMBaseSchema, TimestampedReadSchema


class TransactionBase(ORMBaseSchema):
    transaction_number: str = Field(min_length=1, max_length=64)
    employee_id: UUID
    locker_id: UUID | None = None
    status: str = Field(default="pending", min_length=1, max_length=32)
    asset_snapshot: list[dict] | dict | None = None
    requested_quantity: int = Field(default=0, ge=0)
    fulfilled_quantity: int = Field(default=0, ge=0)
    fulfilled_at: datetime | None = None


class TransactionCreate(TransactionBase):
    pass


class TransactionStatusUpdate(ORMBaseSchema):
    status: str = Field(min_length=1, max_length=32)
    fulfilled_at: datetime | None = None


class TransactionRead(TransactionBase, TimestampedReadSchema):
    id: UUID
    created_at: datetime
