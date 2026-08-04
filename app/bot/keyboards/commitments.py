from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def build_checkin_keyboard(commitment_id: int, log_date, t, with_snooze: bool = True) -> InlineKeyboardMarkup:
    """
    НАЙДЕННЫЙ БАГ: раньше callback_data содержал только commitment_id, без
    даты. Хендлер всегда резолвил "сегодняшний" лог (get_today_log) — значит
    если пользователь нажимал НЕСКОЛЬКОДНЕВНОЙ давности кнопку (протухшее
    сообщение), а на СЕГОДНЯ уже висел новый pending-чек-ин по тому же
    обязательству, старая кнопка тихо отвечала за СЕГОДНЯ вместо того, чтобы
    быть отклонённой как устаревшая. Теперь дата лога зашита в кнопку и
    сверяется в handle-коде (см. commitment_answer_callback).
    """
    date_str = log_date.isoformat()
    row = [
        InlineKeyboardButton(t.COMMIT_CHECKIN_YES_BTN, callback_data=f"commit_ans:{commitment_id}:{date_str}:yes"),
        InlineKeyboardButton(t.COMMIT_CHECKIN_NO_BTN, callback_data=f"commit_ans:{commitment_id}:{date_str}:no"),
    ]
    rows = [row]
    if with_snooze:
        rows.append([InlineKeyboardButton(t.COMMIT_CHECKIN_SNOOZE_BTN, callback_data=f"commit_ans:{commitment_id}:{date_str}:snooze")])
    return InlineKeyboardMarkup(rows)
