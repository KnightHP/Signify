from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import db_session
from app.core.auth import authenticate_admin, authenticate_employee, get_session
from app.services.employee import EmployeeService
from app.services.exceptions import ServiceError


class AdminLoginRequest(BaseModel):
    username: str = Field(min_length=1)
    password: str = Field(min_length=1)


class EmployeeLoginRequest(BaseModel):
    employee_code: str = Field(min_length=1)
    password: str = Field(min_length=1)


class AuthSessionResponse(BaseModel):
    token: str
    role: str
    username: str
    employee_id: UUID | None = None
    employee_code: str | None = None


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/admin/login", response_model=AuthSessionResponse)
def admin_login(payload: AdminLoginRequest) -> AuthSessionResponse:
    session = authenticate_admin(payload.username, payload.password)
    if session is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid admin credentials")
    return AuthSessionResponse(
        token=session.token,
        role=session.role,
        username=session.username,
        employee_id=session.employee_id,
        employee_code=session.employee_code,
    )


@router.post("/employee/login", response_model=AuthSessionResponse)
def employee_login(payload: EmployeeLoginRequest, session: Session = Depends(db_session)) -> AuthSessionResponse:
    try:
        employee = EmployeeService(session).get_by_employee_code(payload.employee_code)
    except ServiceError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Employee not found") from exc

    auth_session = authenticate_employee(payload.employee_code, payload.password, employee.id)
    if auth_session is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid employee credentials")

    return AuthSessionResponse(
        token=auth_session.token,
        role=auth_session.role,
        username=auth_session.username,
        employee_id=auth_session.employee_id,
        employee_code=auth_session.employee_code,
    )


@router.get("/session", response_model=AuthSessionResponse | None)
def read_session(token: str | None = None) -> AuthSessionResponse | None:
    session = get_session(token)
    if session is None:
        return None
    return AuthSessionResponse(
        token=session.token,
        role=session.role,
        username=session.username,
        employee_id=session.employee_id,
        employee_code=session.employee_code,
    )

