from collections.abc import Generator
from uuid import UUID

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.auth import AuthSession, get_session


def db_session() -> Generator[Session, None, None]:
    yield from get_db()


def auth_session_from_request(request: Request) -> AuthSession:
    token = request.headers.get("x-auth-token")
    if token is None:
        authorization = request.headers.get("authorization")
        if authorization and authorization.lower().startswith("bearer "):
            token = authorization.split(" ", 1)[1].strip()
    session = get_session(token)
    if session is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    return session


def require_admin_session(session: AuthSession = Depends(auth_session_from_request)) -> AuthSession:
    if session.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return session


def require_employee_or_admin(employee_id: UUID, session: AuthSession = Depends(auth_session_from_request)) -> AuthSession:
    if session.role == "admin":
        return session
    if session.role == "employee" and session.employee_id == employee_id:
        return session
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Employee access required")
