from sqlalchemy.orm import Session

from app.models.employee import Employee
from app.repositories.employee import EmployeeRepository
from app.services.base import BaseService
from app.services.exceptions import ConflictError, NotFoundError


class EmployeeService(BaseService):
    def __init__(self, session: Session) -> None:
        super().__init__(session)
        self.repository = EmployeeRepository(session)

    def get_employee(self, employee_id) -> Employee:
        employee = self.repository.get(employee_id)
        if employee is None:
            raise NotFoundError("Employee not found")
        return employee

    def get_by_employee_code(self, employee_code: str) -> Employee:
        employee = self.repository.get_by_employee_code(employee_code)
        if employee is None:
            raise NotFoundError("Employee not found")
        return employee

    def list_employees(self, offset: int = 0, limit: int = 100) -> list[Employee]:
        return self.repository.list(offset=offset, limit=limit)

    def create_employee(self, data: dict) -> Employee:
        existing = self.repository.get_by_employee_code(data["employee_code"])
        if existing is not None:
            raise ConflictError("Employee code already exists")

        email = data.get("email")
        if email is not None and self.repository.get_by_email(email) is not None:
            raise ConflictError("Email already exists")

        employee = self.repository.create(data)
        self.session.commit()
        self.session.refresh(employee)
        return employee

    def update_employee(self, employee_id, data: dict) -> Employee:
        employee = self.get_employee(employee_id)

        if "employee_code" in data and data["employee_code"] != employee.employee_code:
            existing = self.repository.get_by_employee_code(data["employee_code"])
            if existing is not None:
                raise ConflictError("Employee code already exists")

        if "email" in data and data["email"] is not None and data["email"] != employee.email:
            existing = self.repository.get_by_email(data["email"])
            if existing is not None:
                raise ConflictError("Email already exists")

        employee = self.repository.update(employee, data)
        self.session.commit()
        self.session.refresh(employee)
        return employee
