"""add_referred_by_to_users

Рефералка: кто пригласил пользователя (deep-link /start ref_<id>). Одна
колонка, без отдельной таблицы — "подтверждён" реферал или нет считается на
лету (referred_by_user_id = X AND quests_done >= 1), см.
app/services/user_service.py::count_confirmed_referrals / get_referral_list
и обсуждение в чате.

Revision ID: a7c4e91f3d05
Revises: f3a1c9d7b220
Create Date: 2026-07-31
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "a7c4e91f3d05"
down_revision: Union[str, None] = "f3a1c9d7b220"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("referred_by_user_id", sa.BigInteger(), sa.ForeignKey("users.id"), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("users", "referred_by_user_id")
