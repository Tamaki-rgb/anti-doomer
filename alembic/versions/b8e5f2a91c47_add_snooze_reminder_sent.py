"""add_snooze_reminder_sent_to_commitment_logs

Найденный баг: recover_snoozed_reminders (восстановление "напомнить через
час" после рестарта бота, см. deadline_checker.py) слала повторный вопрос
на КАЖДОМ старте бота, если лог всё ещё был "отложен и не отвечен" — без
этого флага не было способа запомнить "уже напомнили один раз". При
нескольких рестартах подряд (например, во время накатки патчей) это давало
несколько дублирующихся сообщений одному пользователю.

Revision ID: b8e5f2a91c47
Revises: a7c4e91f3d05
Create Date: 2026-08-06
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "b8e5f2a91c47"
down_revision: Union[str, None] = "a7c4e91f3d05"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "commitment_logs",
        sa.Column("snooze_reminder_sent", sa.Boolean(), server_default=sa.false(), nullable=False),
    )


def downgrade() -> None:
    op.drop_column("commitment_logs", "snooze_reminder_sent")
