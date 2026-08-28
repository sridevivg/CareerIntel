"""
SQLAlchemy declarative base.
All models must import Base from here so Alembic can discover them.
"""
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Import all models here so Alembic autogenerate sees them
# (these imports happen after models are defined)
def import_all_models():
    """Force import of all models for Alembic discovery."""
    import app.models.user          # noqa: F401
    import app.models.resume        # noqa: F401
    import app.models.job           # noqa: F401
    import app.models.analysis      # noqa: F401
    import app.models.interview     # noqa: F401
    import app.models.application   # noqa: F401
    import app.models.feedback      # noqa: F401
