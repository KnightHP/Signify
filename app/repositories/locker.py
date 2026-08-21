from sqlalchemy.orm import Session

from app.models.locker import Locker
from app.repositories.base import BaseRepository


class LockerRepository(BaseRepository[Locker]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Locker)

    def get_by_locker_code(self, locker_code: str) -> Locker | None:
        return self.get_by_field("locker_code", locker_code)

    def get_available_lockers(self) -> list[Locker]:
        return list(self.session.query(Locker).filter(Locker.is_available.is_(True)).all())
