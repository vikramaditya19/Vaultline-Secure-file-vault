"""Add the activity log

Revision ID: 002_activity_log
Revises: 001_initial
Create Date: 2026-11-29
"""

import sqlalchemy as sa
from alembic import op

revision = "002_activity_log"
down_revision = "001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "activity_events",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.String(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("actor_email", sa.String(length=255), nullable=False),
        sa.Column("action", sa.String(length=40), nullable=False),
        # Not a foreign key: the history of a file outlives the file.
        sa.Column("file_id", sa.String(), nullable=True),
        sa.Column("target_email", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_activity_events_user_id", "activity_events", ["user_id"])


def downgrade() -> None:
    op.drop_index("ix_activity_events_user_id", table_name="activity_events")
    op.drop_table("activity_events")
