from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import get_password_hash
from app.models.user import User, UserRole
from app.repositories.user_repository import UserRepository


def seed_initial_admin(db: Session) -> User | None:
    """Create the initial admin account from settings if it does not already exist."""
    if not settings.FIRST_ADMIN_EMAIL or not settings.FIRST_ADMIN_PASSWORD:
        return None

    existing = UserRepository.get_by_email(db, settings.FIRST_ADMIN_EMAIL)
    if existing is not None:
        return existing

    admin = User(
        email=UserRepository.normalize_email(settings.FIRST_ADMIN_EMAIL),
        full_name=settings.FIRST_ADMIN_NAME.strip(),
        hashed_password=get_password_hash(settings.FIRST_ADMIN_PASSWORD),
        role=UserRole.ADMIN.value,
        is_active=True,
        is_verified=True,
        two_factor_enabled=False,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin


def run_seeders() -> None:
    """Ensure schema is ready and execute all database seeders from CLI."""
    import app.models  # noqa: F401
    from app.core.database import Base, engine, ensure_schema_updates

    Base.metadata.create_all(bind=engine)
    ensure_schema_updates(engine)

    with Session(engine) as db:
        existing = UserRepository.get_by_email(db, settings.FIRST_ADMIN_EMAIL)
        admin = seed_initial_admin(db)
        if admin is None:
            print("Admin seed skipped (FIRST_ADMIN_EMAIL or FIRST_ADMIN_PASSWORD not set).")
        elif existing is not None:
            print(f"Admin already exists: {admin.email} (id={admin.id}, role={admin.role})")
        else:
            print(f"Admin seeded successfully: {admin.email} (id={admin.id}, role={admin.role})")


if __name__ == "__main__":
    run_seeders()
