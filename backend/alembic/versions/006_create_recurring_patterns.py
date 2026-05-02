"""create recurring patterns table

Revision ID: 006_create_recurring_patterns
Revises: 005_create_reminders_table
Create Date: 2026-05-01

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '006_create_recurring_patterns'
down_revision: Union[str, None] = '005_create_reminders_table'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Create recurring_patterns table for recurring task automation.

    This migration creates:
    - recurring_patterns table with recurrence rules
    - Indexes for efficient pattern processing
    """
    # Create recurring_patterns table
    op.create_table(
        'recurring_patterns',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('task_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('frequency', sa.String(20), nullable=False),
        sa.Column('interval', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('by_weekday', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('by_monthday', sa.Integer(), nullable=True),
        sa.Column('by_month', sa.Integer(), nullable=True),
        sa.Column('start_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('end_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('rrule_string', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['task_id'], ['tasks.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('task_id', name='uq_task_recurring_pattern')
    )

    # Create indexes for efficient queries
    op.create_index('ix_recurring_patterns_user_id', 'recurring_patterns', ['user_id'])
    op.create_index('ix_recurring_patterns_task_id', 'recurring_patterns', ['task_id'])


def downgrade() -> None:
    """
    Drop recurring_patterns table.

    This is the reverse of the upgrade migration.
    """
    # Drop indexes first
    op.drop_index('ix_recurring_patterns_task_id', table_name='recurring_patterns')
    op.drop_index('ix_recurring_patterns_user_id', table_name='recurring_patterns')

    # Drop the table
    op.drop_table('recurring_patterns')
