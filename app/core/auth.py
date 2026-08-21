from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import secrets
from uuid import UUID


ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

# Demo employee logins used for face enrollment.
DEMO_EMPLOYEE_PASSWORDS: dict[str, str] = {
    "ADMIN-001": "demo123",
    "EMP-1001": "demo123",
    "EMP-1002": "demo123",
    "EMP-1003": "demo123",
}


@dataclass(slots=True)
class AuthSession:
    token: str
    role: str
    username: str
    employee_id: UUID | None
    employee_code: str | None
    expires_at: datetime


_sessions: dict[str, AuthSession] = {}


def _purge_expired_sessions() -> None:
    now = datetime.now(timezone.utc)
    expired = [token for token, session in _sessions.items() if session.expires_at <= now]
    for token in expired:
        _sessions.pop(token, None)


def _create_session(role: str, username: str, employee_id: UUID | None = None, employee_code: str | None = None) -> AuthSession:
    token = secrets.token_urlsafe(32)
    session = AuthSession(
        token=token,
        role=role,
        username=username,
        employee_id=employee_id,
        employee_code=employee_code,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=8),
    )
    _sessions[token] = session
    return session


def authenticate_admin(username: str, password: str) -> AuthSession | None:
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        return _create_session("admin", username=username)
    return None


def authenticate_employee(employee_code: str, password: str, employee_id: UUID) -> AuthSession | None:
    expected_password = DEMO_EMPLOYEE_PASSWORDS.get(employee_code)
    if expected_password is None or expected_password != password:
        return None
    return _create_session("employee", username=employee_code, employee_id=employee_id, employee_code=employee_code)


def get_session(token: str | None) -> AuthSession | None:
    if not token:
        return None
    _purge_expired_sessions()
    return _sessions.get(token)

