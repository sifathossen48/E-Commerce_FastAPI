from collections.abc import Generator

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

connect_args = (
    {"check_same_thread": False}
    if settings.DATABASE_URL.startswith("sqlite")
    else {}
)

engine = create_engine(settings.DATABASE_URL, connect_args=connect_args)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""


def ensure_schema_updates(bind: Engine) -> None:
    """Apply additive column migrations for existing SQLite databases."""
    inspector = inspect(bind)
    tables = set(inspector.get_table_names())
    statements: list[str] = []

    if "users" in tables:
        user_columns = {col["name"] for col in inspector.get_columns("users")}
        if "is_verified" not in user_columns:
            statements.append(
                "ALTER TABLE users ADD COLUMN is_verified BOOLEAN NOT NULL DEFAULT 0"
            )
        if "two_factor_enabled" not in user_columns:
            statements.append(
                "ALTER TABLE users ADD COLUMN two_factor_enabled BOOLEAN NOT NULL DEFAULT 0"
            )

    if "products" in tables:
        product_columns = {col["name"] for col in inspector.get_columns("products")}
        if "category_id" not in product_columns:
            statements.append(
                "ALTER TABLE products ADD COLUMN category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL"
            )

    if statements:
        with bind.begin() as conn:
            for stmt in statements:
                conn.execute(text(stmt))


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and ensure it is closed after use."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

