from datetime import date, timedelta
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.bot.handlers.commitments import commitment_answer_callback
from app.bot.keyboards.commitments import build_checkin_keyboard
from app.bot.locales import en as t
from app.domain.enums import CommitmentLogStatus
from app.services import commitment_service, user_service


def test_build_checkin_keyboard_embeds_the_log_date():
    kb = build_checkin_keyboard(42, date(2026, 1, 15), t, with_snooze=True)
    yes_btn, no_btn = kb.inline_keyboard[0]
    snooze_btn = kb.inline_keyboard[1][0]

    assert yes_btn.callback_data == "commit_ans:42:2026-01-15:yes"
    assert no_btn.callback_data == "commit_ans:42:2026-01-15:no"
    assert snooze_btn.callback_data == "commit_ans:42:2026-01-15:snooze"


@pytest.mark.asyncio
async def test_stale_button_from_a_previous_day_is_rejected_not_misapplied(db):
    """
    Найденный баг: раньше кнопка из старого сообщения (без даты в
    callback_data) отвечала бы за СЕГОДНЯШНИЙ pending-лог, если он есть —
    вместо того чтобы быть отклонённой как устаревшая.
    """
    user = user_service.create_user(db, telegram_user_id=1, hero_name="H", motivation="m", main_goal="g")
    commitment = commitment_service.create_commitment(db, user.id, "Спорт")
    yesterday = date.today() - timedelta(days=1)
    today_log = commitment_service.create_pending_log(db, commitment.id, today=date.today())
    assert today_log.status == CommitmentLogStatus.PENDING.value

    query = MagicMock()
    query.data = f"commit_ans:{commitment.id}:{yesterday.isoformat()}:yes"
    query.from_user.id = 1
    query.answer = AsyncMock()
    update = MagicMock()
    update.callback_query = query
    context = MagicMock()

    await commitment_answer_callback(update, context)

    query.answer.assert_awaited_once()
    args, kwargs = query.answer.call_args
    assert kwargs.get("show_alert") is True  # предупреждение, не тихий ответ

    # Самое главное: сегодняшний лог НЕ был затронут устаревшей кнопкой.
    db.expire_all()
    refreshed_log = commitment_service.get_today_log(db, commitment.id, today=date.today())
    assert refreshed_log.status == CommitmentLogStatus.PENDING.value


@pytest.mark.asyncio
async def test_todays_button_still_works_normally(db):
    user = user_service.create_user(db, telegram_user_id=2, hero_name="H", motivation="m", main_goal="g")
    commitment = commitment_service.create_commitment(db, user.id, "Спорт")
    today_log = commitment_service.create_pending_log(db, commitment.id, today=date.today())

    query = MagicMock()
    query.data = f"commit_ans:{commitment.id}:{date.today().isoformat()}:yes"
    query.from_user.id = 2
    query.answer = AsyncMock()
    query.edit_message_text = AsyncMock()
    update = MagicMock()
    update.callback_query = query
    context = MagicMock()
    context.bot.send_message = AsyncMock()
    context.bot.send_animation = AsyncMock()

    await commitment_answer_callback(update, context)

    db.expire_all()
    refreshed_log = commitment_service.get_today_log(db, commitment.id, today=date.today())
    assert refreshed_log.status == CommitmentLogStatus.YES.value
