"""create task events table

Revision ID: 008_create_task_events
Revises: 007_create_saved_filters
Create Date: 2026-05-01

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '008_create_task_events'
down_revision: Union[str, None] = '007_create_saved_filters'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Create task_events table for audit logging and event sourcing.

    This migration creates:
    - task_events table with event data
    - Indexes for efficient event queries
    """
    # Create task_events table
    op.create_table(
        'task_events',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('event_type', sa.String(50), nullable=False),
        sa.Column('task_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('event_data', postgresql.JSON(astext_type=sa.Text()), nullable=False),
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['task_id'], ['tasks.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # Create indexes for efficient queries
    op.create_index('ix_task_events_user_id', 'task_events', ['user_id'])
    op.create_index('ix_task_events_task_id', 'task_events', ['task_id'])
    op.create_index('ix_task_events_timestamp', 'task_events', ['timestamp'])
    op.create_index('ix_task_events_type', 'task_events', ['event_type'])


def downgrade() -> None:
    """
    Drop task_events table.

    This is the reverse of the upgrade migration.
    """
    # Drop indexes first
    op.drop_index('ix_task_events_type', table_name='task_events')
    op.drop_index('ix_task_events_timestamp', table_name='task_events')
    op.drop_index('ix_task_events_task_id', table_name='task_events')
    op.drop_index('ix_task_events_user_id', table_name='task_events')

    # Drop the table
    op.drop_table('task_events')
