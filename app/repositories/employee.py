from sqlalchemy.orm import Session

from app.models.employee import Employee
from app.repositories.base import BaseRepository


class EmployeeRepository(BaseRepository[Employee]):
    def __init__(self, session: Session) -> None:
        super().__init__(session, Employee)

    def get_by_employee_code(self, employee_code: str) -> Employee | None:
        return self.get_by_field("employee_code", employee_code)

    def get_by_email(self, email: str) -> Employee | None:
        return self.get_by_field("email", email)
