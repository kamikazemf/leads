"""initial_schema

Revision ID: 04227af596f5
Revises:
Create Date: 2026-06-03 01:14:18.604898

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = '04227af596f5'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "leads",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=True),
        sa.Column("phone", sa.String(), nullable=False),
        sa.Column("email", sa.String(), nullable=True),
        sa.Column("intent_type", sa.String(), nullable=False),
        sa.Column("budget", sa.String(), nullable=True),
        sa.Column("location_pref", sa.String(), nullable=True),
        sa.Column("timeline", sa.String(), nullable=True),
        sa.Column("intent_score", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("is_qualified", sa.Boolean(), nullable=True, server_default="false"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=True,
        ),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("retention_expiry", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_anonymized", sa.Boolean(), nullable=True, server_default="false"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_leads_phone", "leads", ["phone"], unique=True)
    op.create_index("ix_leads_email", "leads", ["email"], unique=True)

    op.create_table(
        "chat_sessions",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("channel", sa.String(), nullable=False),
        sa.Column("user_identifier", sa.String(), nullable=True),
        sa.Column("current_state", sa.JSON(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=True,
        ),
        sa.Column("last_interaction", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_chat_sessions_user_identifier", "chat_sessions", ["user_identifier"]
    )


def downgrade() -> None:
    op.drop_index("ix_chat_sessions_user_identifier", table_name="chat_sessions")
    op.drop_table("chat_sessions")
    op.drop_index("ix_leads_email", table_name="leads")
    op.drop_index("ix_leads_phone", table_name="leads")
    op.drop_table("leads")
