from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.schemas.common import ORMBaseSchema, TimestampedReadSchema


class AuditLogBase(ORMBaseSchema):
    employee_id: UUID | None = None
    transaction_id: UUID | None = None
    action: str = Field(min_length=1, max_length=128)
    entity_type: str | None = Field(default=None, max_length=128)
    entity_id: str | None = Field(default=None, max_length=64)
    message: str = Field(min_length=1)


class AuditLogCreate(AuditLogBase):
    pass


class AuditLogRead(AuditLogBase, TimestampedReadSchema):
    id: UUID
    created_at: datetime
