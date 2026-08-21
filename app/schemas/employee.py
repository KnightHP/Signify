from datetime import datetime
from uuid import UUID

from pydantic import EmailStr, Field

from app.schemas.common import ORMBaseSchema, TimestampedReadSchema


class EmployeeBase(ORMBaseSchema):
    employee_code: str = Field(min_length=1, max_length=64)
    full_name: str = Field(min_length=1, max_length=255)
    email: EmailStr | None = None
    department: str | None = Field(default=None, max_length=128)
    face_embedding_path: str | None = None
    is_active: bool = True


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(ORMBaseSchema):
    employee_code: str | None = Field(default=None, min_length=1, max_length=64)
    full_name: str | None = Field(default=None, min_length=1, max_length=255)
    email: EmailStr | None = None
    department: str | None = Field(default=None, max_length=128)
    face_embedding_path: str | None = None
    is_active: bool | None = None


class EmployeeRead(EmployeeBase, TimestampedReadSchema):
    id: UUID
    created_at: datetime
    updated_at: datetime
