"""create saved filters table

Revision ID: 007_create_saved_filters
Revises: 006_create_recurring_patterns
Create Date: 2026-05-01

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '007_create_saved_filters'
down_revision: Union[str, None] = '006_create_recurring_patterns'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Create saved_filters table for user-defined filter combinations.

    This migration creates:
    - saved_filters table with filter criteria
    - Indexes for efficient user-based queries
    """
    # Create saved_filters table
    op.create_table(
        'saved_filters',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('filter_criteria', postgresql.JSON(astext_type=sa.Text()), nullable=False),
        sa.Column('is_default', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'name', name='uq_user_filter_name')
    )

    # Create index on user_id for efficient user-based queries
    op.create_index('ix_saved_filters_user_id', 'saved_filters', ['user_id'])


def downgrade() -> None:
    """
    Drop saved_filters table.

    This is the reverse of the upgrade migration.
    """
    # Drop index first
    op.drop_index('ix_saved_filters_user_id', table_name='saved_filters')

    # Drop the table
    op.drop_table('saved_filters')
