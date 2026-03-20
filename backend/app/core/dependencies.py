from typing import List
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session, select

from ..database import get_session
from ..models.user import User, UserRole
from .security import decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: Session = Depends(get_session),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = decode_token(token)
    if payload is None or payload.get("type") != "access":
        raise credentials_exception

    user_id: int = payload.get("sub")
    if user_id is None:
        raise credentials_exception

    user = session.get(User, int(user_id))
    if user is None or not user.is_active:
        raise credentials_exception

    return user


def require_roles(*roles: UserRole):
    """
    Dependency factory — enforces that the authenticated user has one of
    the given roles. Usage: Depends(require_roles(UserRole.admin))
    """
    async def check(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    f"Insufficient permissions. "
                    f"Required one of: {[r.value for r in roles]}"
                ),
            )
        return current_user
    return check


# ── Convenience dependency shortcuts ──────────────────────────────────────

def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != UserRole.admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


def require_uploader(current_user: User = Depends(get_current_user)) -> User:
    """admin, radiologist, technician can upload."""
    allowed = {UserRole.admin, UserRole.radiologist, UserRole.technician}
    if current_user.role not in allowed:
        raise HTTPException(status_code=403, detail="Upload access required")
    return current_user


def require_editor(current_user: User = Depends(get_current_user)) -> User:
    """admin, radiologist can edit study metadata."""
    allowed = {UserRole.admin, UserRole.radiologist}
    if current_user.role not in allowed:
        raise HTTPException(status_code=403, detail="Editor access required")
    return current_user


def require_soft_delete(current_user: User = Depends(get_current_user)) -> User:
    """admin, radiologist can soft-delete."""
    allowed = {UserRole.admin, UserRole.radiologist}
    if current_user.role not in allowed:
        raise HTTPException(status_code=403, detail="Delete access required")
    return current_user
