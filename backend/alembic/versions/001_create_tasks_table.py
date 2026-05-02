"""create tasks table

Revision ID: 001_create_tasks_table
Revises: 
Create Date: 2026-03-01

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001_create_tasks_table'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Create the tasks table with all required fields and indexes.

    This migration creates:
    - tasks table with UUID primary key
    - user_id column (enforced at service layer, not DB FK)
    - Indexes on user_id and (user_id, completed) for query optimization
    """
    # Create tasks table
    op.create_table(
        'tasks',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('description', sa.String(length=2000), nullable=True),
        sa.Column('completed', sa.Boolean(), nullable=False, default=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id')
    )

    # Create index on user_id for efficient user-based queries
    op.create_index('idx_tasks_user_id', 'tasks', ['user_id'])

    # Create composite index on (user_id, completed) for filtering tasks by completion status
    op.create_index('idx_tasks_user_completed', 'tasks', ['user_id', 'completed'])


def downgrade() -> None:
    """
    Drop the tasks table and all associated indexes.
    
    This is the reverse of the upgrade migration.
    """
    # Drop indexes first
    op.drop_index('idx_tasks_user_completed', table_name='tasks')
    op.drop_index('idx_tasks_user_id', table_name='tasks')
    
    # Drop the table
    op.drop_table('tasks')
