from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.schemas.common import ORMBaseSchema, TimestampedReadSchema


class LockerBase(ORMBaseSchema):
    locker_code: str = Field(min_length=1, max_length=64)
    compartment_number: str = Field(min_length=1, max_length=64)
    is_available: bool = True
    is_locked: bool = True
    assigned_transaction_id: UUID | None = None


class LockerCreate(LockerBase):
    pass


class LockerUpdate(ORMBaseSchema):
    locker_code: str | None = Field(default=None, min_length=1, max_length=64)
    compartment_number: str | None = Field(default=None, min_length=1, max_length=64)
    is_available: bool | None = None
    is_locked: bool | None = None
    assigned_transaction_id: UUID | None = None


class LockerRead(LockerBase, TimestampedReadSchema):
    id: UUID
    created_at: datetime
    updated_at: datetime
