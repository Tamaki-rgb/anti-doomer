"""release announcements + 3 streak freezes for existing users

Revision ID: c1d2e3f4a5b6
Revises: b8e5f2a91c47
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "c1d2e3f4a5b6"
down_revision: Union[str, None] = "b8e5f2a91c47"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "release_deliveries",
        sa.Column("release", sa.String(20), primary_key=True),
        sa.Column("chat_id", sa.BigInteger(), primary_key=True, autoincrement=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now()),
    )
    # Миграция выполняется ровно один раз — фризы не начислятся повторно.
    op.execute("UPDATE users SET streak_freeze_available = streak_freeze_available + 3")
    op.execute("INSERT INTO release_deliveries (release, chat_id) VALUES ('2.0', 0)")


def downgrade() -> None:
    op.drop_table("release_deliveries")
