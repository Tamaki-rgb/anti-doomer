"""add_streak_freeze_to_users

Стрик-фриз: один "билет", защищающий стрик обязательства от полуночного
sweep-сброса, если пользователь не успел ответить (Да/Нет). По одному на
пользователя изначально; пополнение — в будущем через Пропуск/Ивенты (сама
эта миграция никакой логики пополнения не создаёт, только счётчик).
См. app/services/commitment_service.py::apply_streak_freezes и PROGRESS.md.

Revision ID: f3a1c9d7b220
Revises: d9592ea15c58
Create Date: 2026-07-31
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "f3a1c9d7b220"
down_revision: Union[str, None] = "d9592ea15c58"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("streak_freeze_available", sa.Integer(), server_default="1", nullable=False),
    )


def downgrade() -> None:
    op.drop_column("users", "streak_freeze_available")
