from sqlalchemy.orm import Session

from app.models.locker import Locker
from app.repositories.locker import LockerRepository
from app.services.base import BaseService
from app.services.exceptions import ConflictError, LockerUnavailableError, NotFoundError


class LockerService(BaseService):
    def __init__(self, session: Session) -> None:
        super().__init__(session)
        self.repository = LockerRepository(session)

    def get_locker(self, locker_id) -> Locker:
        locker = self.repository.get(locker_id)
        if locker is None:
            raise NotFoundError("Locker not found")
        return locker

    def get_by_locker_code(self, locker_code: str) -> Locker:
        locker = self.repository.get_by_locker_code(locker_code)
        if locker is None:
            raise NotFoundError("Locker not found")
        return locker

    def list_lockers(self, offset: int = 0, limit: int = 100) -> list[Locker]:
        return self.repository.list(offset=offset, limit=limit)

    def create_locker(self, data: dict) -> Locker:
        if self.repository.get_by_locker_code(data["locker_code"]) is not None:
            raise ConflictError("Locker code already exists")

        if self.repository.get_by_field("compartment_number", data["compartment_number"]) is not None:
            raise ConflictError("Compartment number already exists")

        locker = self.repository.create(data)
        self.session.commit()
        self.session.refresh(locker)
        return locker

    def update_locker(self, locker_id, data: dict) -> Locker:
        locker = self.get_locker(locker_id)

        if "locker_code" in data and data["locker_code"] != locker.locker_code:
            existing = self.repository.get_by_locker_code(data["locker_code"])
            if existing is not None:
                raise ConflictError("Locker code already exists")

        if "compartment_number" in data and data["compartment_number"] != locker.compartment_number:
            existing = self.repository.get_by_field("compartment_number", data["compartment_number"])
            if existing is not None:
                raise ConflictError("Compartment number already exists")

        locker = self.repository.update(locker, data)
        self.session.commit()
        self.session.refresh(locker)
        return locker

    def assign_available_locker(self, transaction_id) -> Locker:
        available_lockers = self.repository.get_available_lockers()
        if not available_lockers:
            raise LockerUnavailableError("No lockers available")

        locker = available_lockers[0]
        locker.is_available = False
        locker.is_locked = True
        locker.assigned_transaction_id = transaction_id
        self.session.flush()
        return locker

    def release_locker(self, locker_id) -> Locker:
        locker = self.get_locker(locker_id)
        locker.is_available = True
        locker.is_locked = True
        locker.assigned_transaction_id = None
        self.session.flush()
        return locker
