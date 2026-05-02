"""add advanced task fields

Revision ID: 003_add_advanced_task_fields
Revises: 002_create_conversations_and_messages_tables
Create Date: 2026-05-01

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '003_add_advanced_task_fields'
down_revision: Union[str, None] = '002_create_conversations_and_messages_tables'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Add advanced task management fields to tasks table.

    This migration adds:
    - due_date: Optional deadline for task completion
    - priority: Task priority level (high, medium, low, none)
    - version: Version number for optimistic locking
    - recurrence_parent_id: Reference to parent task for recurring instances
    - Indexes for efficient querying
    """
    # Add new columns
    op.add_column('tasks', sa.Column('due_date', sa.DateTime(timezone=True), nullable=True))
    op.add_column('tasks', sa.Column('priority', sa.String(10), nullable=True))
    op.add_column('tasks', sa.Column('version', sa.Integer(), nullable=False, server_default='1'))
    op.add_column('tasks', sa.Column('recurrence_parent_id', postgresql.UUID(as_uuid=True), nullable=True))

    # Add foreign key for recurrence_parent_id (self-referencing)
    op.create_foreign_key(
        'fk_tasks_recurrence_parent',
        'tasks', 'tasks',
        ['recurrence_parent_id'], ['id'],
        ondelete='SET NULL'
    )

    # Add indexes for efficient querying
    op.create_index('ix_tasks_due_date', 'tasks', ['due_date'])
    op.create_index('ix_tasks_priority', 'tasks', ['priority'])
    op.create_index('ix_tasks_user_due_date', 'tasks', ['user_id', 'due_date'])
    op.create_index('ix_tasks_user_priority', 'tasks', ['user_id', 'priority'])


def downgrade() -> None:
    """
    Remove advanced task management fields from tasks table.

    This is the reverse of the upgrade migration.
    """
    # Drop indexes first
    op.drop_index('ix_tasks_user_priority', table_name='tasks')
    op.drop_index('ix_tasks_user_due_date', table_name='tasks')
    op.drop_index('ix_tasks_priority', table_name='tasks')
    op.drop_index('ix_tasks_due_date', table_name='tasks')

    # Drop foreign key
    op.drop_constraint('fk_tasks_recurrence_parent', 'tasks', type_='foreignkey')

    # Drop columns
    op.drop_column('tasks', 'recurrence_parent_id')
    op.drop_column('tasks', 'version')
    op.drop_column('tasks', 'priority')
    op.drop_column('tasks', 'due_date')
