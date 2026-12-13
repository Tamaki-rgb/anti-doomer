"""
Профиль/статистика/лидерборд/история/состав гильдии/help.

Отличия от оригинала:
- `title_service.get_active_title/get_card_info` и т.п. заменены на
  обобщённый `item_service` (ItemType.TITLE/ItemType.CARD).
- `t.XP_PER_LEVEL`/`t.TITLES` (которых в локали больше нет — баланс уехал в
  app/domain/balance) заменены на `balance.xp_needed_for_next_level()` и
  `balance.next_reputation_tier_threshold()` + имя тира берётся из
  `t.REPUTATION_TITLE_NAMES[idx]`.
"""
from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.error import BadRequest
from telegram.ext import ContextTypes

from app.bot.handlers.registration import _MARKDOWN_BREAKING_CHARS
from app.bot.locales import get_locale
from app.db.session import session_scope
from app.domain import balance
from app.domain.enums import GuildRole, ItemType
from app.services import achievement_service, guild_service, item_service, user_service


def _target_message(update: Update):
    return update.message or (update.callback_query.message if update.callback_query else None)


async def _safe_edit_message(query, text: str, parse_mode: str | None = None, reply_markup=None) -> bool:
    try:
        await query.edit_message_text(text, parse_mode=parse_mode, reply_markup=reply_markup)
        return True
    except BadRequest as exc:
        msg = str(exc)
        if "Message is not modified" in msg:
            return False
        raise


async def show_profile(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    active_card_info = None
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            msg = _target_message(update)
            if msg:
                await msg.reply_text(get_locale("en").NOT_REGISTERED, parse_mode="Markdown")
            return

        restored = user_service.ensure_active_guild(db, user)
        if not restored:
            t = get_locale(user.language_code)
            keyboard = InlineKeyboardMarkup([[InlineKeyboardButton(t.JOIN_GUILD_BUTTON, callback_data="join_guild_intro")]])
            msg = _target_message(update)
            if msg:
                await msg.reply_text(t.JOIN_GUILD_INSTRUCTIONS, parse_mode="Markdown", reply_markup=keyboard)
            return

        t = get_locale(user.language_code)
        achievements = achievement_service.get_user_achievements(db, user.id)

        role_line = ""
        if user.active_guild_id:
            m = user_service.get_membership(db, user.id, user.active_guild_id)
            if m:
                ri = getattr(t, "ROLE_ICONS", {}).get(m.role, "⚔️")
                rl = t.ROLE_LABELS.get(m.role, "")
                role_line = f"\n🎭 {t.PROFILE_ROLE_WORD}: {ri} {rl}"

        active_title = item_service.get_active_item(db, user.id, ItemType.TITLE)
        custom_title_line = ""
        if active_title:
            ti = item_service.get_item_info(db, ItemType.TITLE, active_title.item_code)
            if ti:
                custom_title_line = f"\n🎖 {t.PROFILE_TITLE_WORD}: *«{ti.name}»*"

        active_card = item_service.get_active_item(db, user.id, ItemType.CARD)
        if active_card:
            active_card_info = item_service.get_item_info(db, ItemType.CARD, active_card.item_code)

        premium_line = ""
        if user_service.is_personal_premium_active(user):
            emoji = user.custom_emoji or "👑"
            premium_line = f"\n{emoji} *{t.PROFILE_PATRON_LABEL}*"

        # Дополнительная защита при показе (не только при вводе — см.
        # inventory.py::set_note): если заметка сохранена ДО этого фикса и
        # уже содержит ломающие Markdown символы, профиль всё равно не должен
        # падать при показе.
        safe_note = user.personal_note.translate(_MARKDOWN_BREAKING_CHARS) if user.personal_note else None
        note_line = f"\n💬 _{safe_note}_" if safe_note else ""
        display_name = user_service.get_display_name(user)

        if achievements:
            icons = " ".join(
                t.ACHIEVEMENTS_CATALOG[a.code]["icon"] for a in achievements if a.code in t.ACHIEVEMENTS_CATALOG
            )
            ach_line = t.ACHIEVEMENTS_LINE.format(achievements=icons)
        else:
            ach_line = t.NO_ACHIEVEMENTS

        reg_date = user.created_at.strftime("%d.%m.%Y")
        extra_lines = custom_title_line + premium_line + note_line + role_line

        text = t.PROFILE_TEXT.format(
            hero_name=display_name, main_goal=user.main_goal, extra_lines=extra_lines,
            level=user.level, level_name=t.get_level_name(user.level), xp=user.xp,
            reputation=user.reputation, title=t.get_title(user.reputation),
            current_streak=user.current_streak, best_streak=user.best_streak,
            quests_done=user.quests_done, quests_failed=user.quests_failed,
            reg_date=reg_date, achievements_line=ach_line,
        )

    msg = _target_message(update)
    if not msg:
        return
    profile_kb = InlineKeyboardMarkup([[
        InlineKeyboardButton(t.PROFILE_STATS_BTN, callback_data="profile:stats"),
        InlineKeyboardButton(t.PROFILE_SETTINGS_BTN, callback_data="profile:settings"),
    ], [
        InlineKeyboardButton(t.PROFILE_PETS_BTN, callback_data="profile:pets"),
        InlineKeyboardButton(t.PROFILE_REFERRALS_BTN, callback_data="profile:referrals"),
    ]])
    if active_card_info:
        await msg.reply_photo(photo=active_card_info.image_file_id, caption=text, parse_mode="Markdown", reply_markup=profile_kb)
    else:
        await msg.reply_text(text, parse_mode="Markdown", reply_markup=profile_kb)


async def profile_stats_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.callback_query.answer()
    await show_stats(update, context)


async def profile_pets_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        t = get_locale(user.language_code if user else "en")
    await query.message.reply_text(t.PETS_COMING_SOON, parse_mode="Markdown")


async def profile_referrals_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Личная реферальная ссылка + список приглашённых (см.
    user_service.get_referral_list/count_confirmed_referrals). "Подтверждён" =
    выполнил хотя бы 1 квест — см. app/domain/rewards.REFERRAL_RULES за
    порогами титулов.
    """
    query = update.callback_query
    await query.answer()
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        if not user:
            return
        t = get_locale(user.language_code)
        invited = user_service.get_referral_list(db, user.id)
        confirmed_count = sum(1 for u in invited if u.quests_done >= 1)

    bot_username = (await context.bot.get_me()).username
    link = f"https://t.me/{bot_username}?start=ref_{user.id}"

    text = t.REFERRAL_INFO_HEADER.format(link=link, confirmed=confirmed_count, total=len(invited))
    if invited:
        text += "\n"
        for u in invited:
            status = t.REFERRAL_CONFIRMED_MARK if u.quests_done >= 1 else t.REFERRAL_PENDING_MARK
            text += t.REFERRAL_ROW.format(status=status, hero_name=u.hero_name)

    await query.message.reply_text(text, parse_mode="Markdown", disable_web_page_preview=True)


async def open_profile_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.callback_query:
        await update.callback_query.answer()
    await show_profile(update, context)


async def show_stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """📈 Моя статистика — детальный раздел."""
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            msg = _target_message(update)
            if msg:
                await msg.reply_text(get_locale("en").NOT_REGISTERED, parse_mode="Markdown")
            return
        t = get_locale(user.language_code)

        total = user.quests_done + user.quests_failed
        rate = round(user.quests_done / total * 100) if total > 0 else 0
        reg_date = user.created_at.strftime("%d.%m.%Y")

        next_level = user.level + 1
        xp_needed = balance.xp_needed_for_next_level(user.level)
        if xp_needed:
            xp_left = xp_needed - user.xp
            xp_line = t.STATS_XP_LEFT.format(xp=user.xp, next_level=next_level, xp_left=xp_left)
        else:
            xp_line = t.STATS_XP_MAX.format(xp=user.xp)

        next_title_line = ""
        threshold = balance.next_reputation_tier_threshold(user.reputation)
        if threshold:
            low, tier_index = threshold
            rep_left = low - user.reputation
            next_title_line = t.STATS_NEXT_TITLE.format(title=t.REPUTATION_TITLE_NAMES[tier_index], rep_left=rep_left)

        hero_name, level, level_name = user.hero_name, user.level, t.get_level_name(user.level)
        reputation, current_streak, best_streak = user.reputation, user.current_streak, user.best_streak
        quests_done, quests_failed = user.quests_done, user.quests_failed

    msg = _target_message(update)
    if msg:
        await msg.reply_text(
            t.STATS_TEXT.format(
                hero_name=hero_name, reg_date=reg_date, level=level, level_name=level_name, xp_line=xp_line,
                reputation=reputation, next_title_line=next_title_line, current_streak=current_streak,
                best_streak=best_streak, quests_done=quests_done, quests_failed=quests_failed, rate=rate,
            ),
            parse_mode="Markdown",
        )


async def show_leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Открывается по кнопке "Гильдия" — лидерборд + инлайн-кнопки История/Сменить гильдию."""
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            msg = _target_message(update)
            if msg:
                await msg.reply_text(get_locale("en").NOT_IN_GUILD, parse_mode="Markdown")
            return
        if not user.active_guild_id:
            from app.bot.handlers.guild import show_join_guild_intro
            await show_join_guild_intro(update, context)
            return
        t = get_locale(user.language_code)
        guild = guild_service.get_guild_by_id(db, user.active_guild_id)
        leaders = user_service.get_guild_leaderboard(db, user.active_guild_id)

        msg = _target_message(update)
        if not leaders:
            if msg:
                await msg.reply_text(t.LEADERBOARD_EMPTY)
            return

        badge = " 🏰" if guild.is_premium else ""
        text = t.LEADERBOARD_HEADER.format(guild_title=guild.title + badge)
        for i, member in enumerate(leaders[:10], start=1):
            medal = t.MEDALS.get(i, "▸")
            pm_icon = (member.custom_emoji or "👑") + " " if user_service.is_personal_premium_active(member) else ""
            text += t.LEADERBOARD_ROW.format(
                rank=i, medal=medal, hero_name=f"{pm_icon}{member.hero_name}",
                reputation=member.reputation, level=member.level, title=t.get_title(member.reputation),
            )

    if not msg:
        return
    guild_kb = InlineKeyboardMarkup([[
        InlineKeyboardButton(t.GUILD_HISTORY_BTN, callback_data="guild:history"),
        InlineKeyboardButton(t.GUILD_SWITCH_BTN, callback_data="guild:switch"),
    ]])
    await msg.reply_text(text, parse_mode="Markdown", reply_markup=guild_kb)


async def _leaderboard_menu_text_and_kb(db, user):
    t = get_locale(user.language_code)
    text = t.LEADERBOARD_MENU_HEADER
    rank_info = user_service.get_guild_rank(db, user)
    if rank_info:
        rank, total = rank_info
        guild = guild_service.get_guild_by_id(db, user.active_guild_id)
        text += t.LEADERBOARD_YOUR_GUILD_RANK.format(guild_title=guild.title, rank=rank, total=total)
    else:
        text += t.LEADERBOARD_NOT_IN_GUILD
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton(t.LEADERBOARD_XP_BTN, callback_data="global_lb:xp"),
        InlineKeyboardButton(t.LEADERBOARD_REP_BTN, callback_data="global_lb:rep"),
    ]])
    return text, kb


async def show_leaderboard_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Открывается по кнопке "🏆 Лидерборд" внутри "Мои квесты" (см.
    app/bot/handlers/quest.py::my_quests) — НЕ путать с show_leaderboard()
    выше, тот остался под кнопкой "Гильдия" без изменений. Здесь: место
    в своей гильдии + переключение на глобальные топы (по XP / по репутации).
    """
    query = update.callback_query
    if query:
        await query.answer()
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            return
        text, kb = await _leaderboard_menu_text_and_kb(db, user)

    msg = _target_message(update)
    if msg:
        await msg.reply_text(text, parse_mode="Markdown", reply_markup=kb)


async def leaderboard_back_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        if not user:
            return
        text, kb = await _leaderboard_menu_text_and_kb(db, user)
    await _safe_edit_message(query, text, parse_mode="Markdown", reply_markup=kb)


async def global_leaderboard_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Топ-10 по всему боту — по XP или по репутации (см. user_service.get_global_leaderboard)."""
    query = update.callback_query
    await query.answer()
    _, order_by = query.data.split(":")  # "global_lb:xp" или "global_lb:rep"

    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, query.from_user.id)
        t = get_locale(user.language_code if user else "ru")
        leaders = user_service.get_global_leaderboard(db, order_by=order_by, limit=10)

        header = t.GLOBAL_LEADERBOARD_XP_HEADER if order_by == "xp" else t.GLOBAL_LEADERBOARD_REP_HEADER
        text = header
        for i, member in enumerate(leaders, start=1):
            medal = t.MEDALS.get(i, "▸")
            guild_name = (
                member.active_guild.title
                if member.active_guild_id and member.active_guild
                else t.GLOBAL_LEADERBOARD_NO_GUILD
            )
            if order_by == "xp":
                text += t.GLOBAL_LEADERBOARD_XP_ROW.format(
                    rank=i, medal=medal, hero_name=member.hero_name, guild_name=guild_name,
                    xp=member.xp, level=member.level,
                )
            else:
                text += t.GLOBAL_LEADERBOARD_REP_ROW.format(
                    rank=i, medal=medal, hero_name=member.hero_name, guild_name=guild_name,
                    reputation=member.reputation, title=t.get_title(member.reputation),
                )

    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton(t.LEADERBOARD_XP_BTN, callback_data="global_lb:xp"),
         InlineKeyboardButton(t.LEADERBOARD_REP_BTN, callback_data="global_lb:rep")],
        [InlineKeyboardButton(t.LEADERBOARD_BACK_BTN, callback_data="menu:leaderboard_back")],
    ])
    await _safe_edit_message(query, text, parse_mode="Markdown", reply_markup=kb)


async def guild_history_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.callback_query.answer()
    await show_history(update, context)


async def guild_switch_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    from app.bot.handlers.registration import switch_guild
    await update.callback_query.answer()
    await switch_guild(update, context)


async def show_history(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        msg = _target_message(update)
        if not user or not user.active_guild_id:
            if msg:
                await msg.reply_text(get_locale("en").NOT_IN_GUILD, parse_mode="Markdown")
            return
        t = get_locale(user.language_code)
        guild = guild_service.get_guild_by_id(db, user.active_guild_id)
        events = guild_service.get_guild_history(db, user.active_guild_id, 15)
        members = guild_service.get_guild_members(db, user.active_guild_id)

        owner = next((m for m in members if m.role == GuildRole.OWNER.value), None)
        admins = [m for m in members if m.role == GuildRole.ADMIN.value]
        owner_name = owner.user.hero_name if owner else t.NO_OWNER_PLACEHOLDER
        admin_names = [m.user.hero_name for m in admins]
        member_count = len(members)

        events_data = []
        for ev in events:
            hero = ev.user.hero_name if ev.user else "—"
            quest = ev.quest.title if ev.quest else (ev.payload or "")
            dt = ev.created_at.strftime("%d.%m %H:%M")
            events_data.append((ev.event_type, hero, quest, dt))

        guild_title = guild.title

    header = t.HISTORY_HEADER.format(guild_title=guild_title)
    header += t.HISTORY_MEMBERS_WORD
    header += t.HISTORY_OWNER_LINE.format(owner_name=owner_name, owner_label=t.LABEL_OWNER)
    for name in admin_names:
        header += t.HISTORY_ADMIN_LINE.format(admin_name=name, admin_label=t.LABEL_ADMIN)
    header += t.HISTORY_MEMBER_COUNT.format(count=member_count)
    header += "─────────────────\n\n"

    if not events_data:
        await update.message.reply_text(header + t.HISTORY_EMPTY, parse_mode="Markdown")
        return

    text = header
    for ev_type, hero_name, quest_title, date_str in events_data:
        tmpl = t.HISTORY_EVENT_TEMPLATES.get(ev_type, t.HISTORY_EVENT_FALLBACK)
        try:
            line = tmpl.format(hero_name=hero_name, quest_title=quest_title)
        except Exception:
            line = f"▸ {hero_name}"
        text += f"_{date_str}_ — {line}\n"

    await update.message.reply_text(text, parse_mode="Markdown")


async def show_members(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user or not user.active_guild_id:
            await update.message.reply_text(get_locale("en").NOT_IN_GUILD, parse_mode="Markdown")
            return
        t = get_locale(user.language_code)
        guild = guild_service.get_guild_by_id(db, user.active_guild_id)
        members = guild_service.get_guild_members(db, user.active_guild_id)

        order = {GuildRole.OWNER.value: 0, GuildRole.ADMIN.value: 1, GuildRole.MEMBER.value: 2}
        ms = sorted(members, key=lambda m: (order.get(m.role, 3), -m.user.reputation))
        data = [
            (m.role, m.user.hero_name, user_service.is_personal_premium_active(m.user), m.user.custom_emoji, m.user.reputation)
            for m in ms
        ]
        gp, title = guild.is_premium, guild.title

    badge = " 🏰" if gp else ""
    text = t.MEMBERS_HEADER.format(guild_title=title + badge)
    ri = getattr(t, "ROLE_ICONS", {"OWNER": "👑", "ADMIN": "🛡", "MEMBER": "⚔️"})
    for role, hero_name, is_premium, custom_emoji, reputation in data:
        pm = (custom_emoji or "👑") + " " if is_premium else ""
        text += f"{ri.get(role, '⚔️')} {pm}*{hero_name}* — {t.get_title(reputation)} | {reputation}\n"

    await update.message.reply_text(text, parse_mode="Markdown")


async def show_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    with session_scope() as db:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        t = get_locale(user.language_code if user else "en")
    await update.message.reply_text(t.HELP_TEXT, parse_mode="Markdown")
