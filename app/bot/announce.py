"""Одноразовая рассылка об обновлении (кому уже ушло — помнит БД)."""
from __future__ import annotations

import asyncio
import logging

from sqlalchemy import select

from app.bot.keyboards.common import main_menu_keyboard
from app.bot.locales import get_locale
from app.bot.texts import tx
from app.db.models.guild import Guild
from app.db.models.release_delivery import ReleaseDelivery
from app.db.models.user import User
from app.db.session import session_scope

logger = logging.getLogger(__name__)
RELEASE = "2.0"


async def announce_release(app) -> None:
    with session_scope() as db:
        marker = db.get(ReleaseDelivery, (RELEASE, 0))
        if not marker:
            return
        done = set(db.scalars(select(ReleaseDelivery.chat_id).where(ReleaseDelivery.release == RELEASE)))
        targets = [(u.telegram_user_id, u.language_code, True)
                   for u in db.scalars(select(User).where(User.created_at <= marker.created_at))]
        targets += [(g.telegram_chat_id, "ru", False)
                    for g in db.scalars(select(Guild).where(Guild.created_at <= marker.created_at))]

    sent = 0
    for chat_id, lang, is_user in targets:
        if chat_id in done:
            continue
        # Сначала помечаем: лучше пропустить одного, чем слать дубли после рестарта.
        with session_scope() as db:
            db.add(ReleaseDelivery(release=RELEASE, chat_id=chat_id))
        try:
            if is_user:
                await app.bot.send_message(chat_id, tx(lang, "RELEASE"),
                                           reply_markup=main_menu_keyboard(get_locale(lang)))
            else:
                await app.bot.send_message(chat_id, tx(lang, "RELEASE_GUILD"))
            sent += 1
        except Exception as e:
            logger.warning("Release notify error %s: %s", chat_id, e)
        await asyncio.sleep(0.05)
    if sent:
        logger.info("Сообщение об обновлении отправлено: %d", sent)
