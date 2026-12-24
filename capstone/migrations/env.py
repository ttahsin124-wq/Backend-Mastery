"""Connects Alembic to our settings and tables (lesson 15)."""

from alembic import context
from app.db import Base, UtcDateTime, get_engine


def render_item(kind, item, _context):
    """Migrations must keep working when the app changes, so don't import from it."""
    if kind == "type" and isinstance(item, UtcDateTime):
        return "sa.DateTime(timezone=True)"
    return False


with get_engine().connect() as connection:
    context.configure(
        connection=connection,
        target_metadata=Base.metadata,
        render_item=render_item,
        render_as_batch=connection.dialect.name == "sqlite",  # SQLite can't change columns
    )
    with context.begin_transaction():
        context.run_migrations()
