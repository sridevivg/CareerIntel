"""
Cross-dialect UUID column type.
Works with both PostgreSQL (native UUID) and SQLite (VARCHAR, for tests).
"""
import uuid
from sqlalchemy import String, TypeDecorator
from sqlalchemy.dialects.postgresql import UUID as PgUUID


class UUID(TypeDecorator):
    """
    Platform-independent UUID type.
    - PostgreSQL: native UUID column
    - SQLite / other: VARCHAR(36)
    """
    impl = String(36)
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql":
            return dialect.type_descriptor(PgUUID(as_uuid=True))
        return dialect.type_descriptor(String(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if dialect.name == "postgresql":
            return value  # psycopg2 handles UUID objects natively
        if isinstance(value, uuid.UUID):
            return str(value)
        return str(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(str(value))
