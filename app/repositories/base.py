from collections.abc import Mapping
from typing import Any, Generic, TypeVar
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.base import Base


ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    def __init__(self, session: Session, model: type[ModelType]) -> None:
        self.session = session
        self.model = model

    def get(self, entity_id: UUID) -> ModelType | None:
        return self.session.get(self.model, entity_id)

    def get_by_field(self, field_name: str, value: Any) -> ModelType | None:
        statement = select(self.model).where(getattr(self.model, field_name) == value)
        return self.session.scalar(statement)

    def list(self, offset: int = 0, limit: int = 100) -> list[ModelType]:
        statement = select(self.model).offset(offset).limit(limit)
        return list(self.session.scalars(statement).all())

    def create(self, data: Mapping[str, Any]) -> ModelType:
        entity = self.model(**dict(data))
        self.session.add(entity)
        self.session.flush()
        return entity

    def update(self, entity: ModelType, data: Mapping[str, Any]) -> ModelType:
        for key, value in data.items():
            setattr(entity, key, value)
        self.session.flush()
        return entity

    def delete(self, entity: ModelType) -> None:
        self.session.delete(entity)
        self.session.flush()
