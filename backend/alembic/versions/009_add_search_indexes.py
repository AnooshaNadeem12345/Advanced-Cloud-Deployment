"""add search indexes

Revision ID: 009_add_search_indexes
Revises: 008_create_task_events
Create Date: 2026-05-01

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import TSVECTOR

# revision identifiers, used by Alembic.
revision: str = '009_add_search_indexes'
down_revision: Union[str, None] = '008_create_task_events'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Add full-text search support to tasks table.

    This migration adds:
    - search_vector column (tsvector) for full-text search
    - GIN index on search_vector for fast search queries
    - Trigger to auto-update search_vector on insert/update
    """
    # Add tsvector column
    op.add_column('tasks', sa.Column('search_vector', TSVECTOR, nullable=True))

    # Create GIN index for full-text search
    op.create_index(
        'ix_tasks_search',
        'tasks',
        ['search_vector'],
        postgresql_using='gin'
    )

    # Create trigger to auto-update search_vector
    op.execute("""
        CREATE TRIGGER tasks_search_update
        BEFORE INSERT OR UPDATE ON tasks
        FOR EACH ROW EXECUTE FUNCTION
        tsvector_update_trigger(
            search_vector,
            'pg_catalog.english',
            title,
            description
        );
    """)

    # Populate existing rows with search_vector
    op.execute("""
        UPDATE tasks
        SET search_vector = to_tsvector('english', COALESCE(title, '') || ' ' || COALESCE(description, ''));
    """)


def downgrade() -> None:
    """
    Remove full-text search support from tasks table.

    This is the reverse of the upgrade migration.
    """
    # Drop trigger first
    op.execute("DROP TRIGGER IF EXISTS tasks_search_update ON tasks;")

    # Drop index
    op.drop_index('ix_tasks_search', table_name='tasks')

    # Drop column
    op.drop_column('tasks', 'search_vector')
