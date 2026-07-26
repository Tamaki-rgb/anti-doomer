from __future__ import annotations

import math
from datetime import datetime

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from app.bot.locales import get_locale


def format_deadline_label(deadline: datetime, now: datetime | None = None, t=None) -> str:
    t = t or get_locale("en")
    current_time = now or datetime.utcnow()
    delta = deadline - current_time
    if delta.total_seconds() <= 0:
        return t.DEADLINE_IN_HOURS_0

    total_hours = math.ceil(delta.total_seconds() / 3600)
    if total_hours < 24:
        return t.DEADLINE_IN_HOURS.format(hours=total_hours)

    total_days = math.ceil(delta.total_seconds() / 86400)
    return t.DEADLINE_IN_DAYS.format(days=total_days)


def localized_cancel_kb(t) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[InlineKeyboardButton(t.BTN_CANCEL, callback_data="quest_cancel")]])


def make_progress_bar(current: int, total: int, width: int = 8) -> str:
    filled = int(width * current / total) if total > 0 else 0
    return "█" * filled + "░" * (width - filled)


def build_vote_keyboard(quest_id: int, yes: int, no: int, votes_needed: int) -> InlineKeyboardMarkup:
    yes_bar = make_progress_bar(yes, votes_needed)
    no_bar = make_progress_bar(no, votes_needed)
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(f"✅ {yes_bar} {yes}/{votes_needed}", callback_data=f"vote_yes:{quest_id}"),
        InlineKeyboardButton(f"❌ {no_bar} {no}/{votes_needed}", callback_data=f"vote_no:{quest_id}"),
    ]])
