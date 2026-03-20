"""
seed.py
Seeds the default admin user into the database on first startup.
Safe to call on every restart — only creates the admin if no admin exists.
Credentials are read from .env (ADMIN_USERNAME, ADMIN_EMAIL, ADMIN_PASSWORD).
"""
import logging
from datetime import datetime

from sqlmodel import Session, select

from app.database import engine
from app.models.user import User, UserRole
from app.core.security import hash_password
from app.config import get_settings

log = logging.getLogger(__name__)


def seed_admin() -> None:
    settings = get_settings()

    with Session(engine) as session:
        existing_admin = session.exec(
            select(User).where(User.role == UserRole.admin)
        ).first()

        if existing_admin:
            log.info("[Seed] Admin user already exists — skipping seed.")
            return

        admin = User(
            username=settings.admin_username,
            email=settings.admin_email,
            hashed_password=hash_password(settings.admin_password),
            role=UserRole.admin,
            is_active=True,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        session.add(admin)
        session.commit()
        log.info(
            "[Seed] Admin user created: username=%s  email=%s",
            settings.admin_username,
            settings.admin_email,
        )


if __name__ == "__main__":
    # Can also be run standalone: python seed.py
    logging.basicConfig(level=logging.INFO)
    seed_admin()
