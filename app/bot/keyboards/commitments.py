from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def build_checkin_keyboard(commitment_id: int, t, with_snooze: bool = True) -> InlineKeyboardMarkup:
    row = [
        InlineKeyboardButton(t.COMMIT_CHECKIN_YES_BTN, callback_data=f"commit_ans:{commitment_id}:yes"),
        InlineKeyboardButton(t.COMMIT_CHECKIN_NO_BTN, callback_data=f"commit_ans:{commitment_id}:no"),
    ]
    rows = [row]
    if with_snooze:
        rows.append([InlineKeyboardButton(t.COMMIT_CHECKIN_SNOOZE_BTN, callback_data=f"commit_ans:{commitment_id}:snooze")])
    return InlineKeyboardMarkup(rows)
