from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from db.session import get_session
from bot.services import user_service, guild_service
from bot.services.achievement_service import get_user_achievements
from bot.services.title_service import (
    get_active_title, get_title_info,
    get_active_card, get_card_info,
)
from bot.locales import get_locale


async def show_profile(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            target_message = update.message or (update.callback_query.message if update.callback_query else None)
            if target_message:
                await target_message.reply_text(get_locale("en").NOT_REGISTERED, parse_mode="Markdown")
            return

        restored = user_service.ensure_active_guild(db, user)
        if not restored:
            t = get_locale(user.language_code)
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton(t.JOIN_GUILD_BUTTON, callback_data="join_guild_intro")],
            ])
            target_message = update.message or (update.callback_query.message if update.callback_query else None)
            if target_message:
                await target_message.reply_text(t.JOIN_GUILD_INSTRUCTIONS, parse_mode="Markdown", reply_markup=keyboard)
            return

        t = get_locale(user.language_code)
        achievements = get_user_achievements(db, user.id)

        role_line = ""
        if user.active_guild_id:
            m = user_service.get_membership(db, user.id, user.active_guild_id)
            if m:
                ri = getattr(t, "ROLE_ICONS", {}).get(m.role, "⚔️")
                rl = t.ROLE_LABELS.get(m.role, "")
                role_line = f"\n🎭 {t.PROFILE_ROLE_WORD}: {ri} {rl}"

        active_title_ut  = get_active_title(db, user.id)
        custom_title_line = ""
        if active_title_ut:
            ti = get_title_info(db, active_title_ut.title_code)
            if ti:
                custom_title_line = f"\n🎖 {t.PROFILE_TITLE_WORD}: *«{ti.name}»*"

        active_card_uc   = get_active_card(db, user.id)
        active_card_info = None
        if active_card_uc:
            active_card_info = get_card_info(db, active_card_uc.card_code)

        premium_line = ""
        if user_service.is_personal_premium_active(user):
            emoji        = user.custom_emoji or "👑"
            premium_line = f"\n{emoji} *{t.PROFILE_PATRON_LABEL}*"

        note_line = f"\n💬 _{user.personal_note}_" if user.personal_note else ""
        display_name = user_service.get_display_name(user)

        # Иконки достижений
        if achievements:
            icons = " ".join(
                t.ACHIEVEMENTS_CATALOG[a.code]["icon"]
                for a in achievements
                if a.code in t.ACHIEVEMENTS_CATALOG
            )
            ach_line = t.ACHIEVEMENTS_LINE.format(achievements=icons)
        else:
            ach_line = t.NO_ACHIEVEMENTS

        reg_date = user.created_at.strftime("%d.%m.%Y")

        extra_lines = custom_title_line + premium_line + note_line + role_line

        text = t.PROFILE_TEXT.format(
            hero_name=display_name,
            main_goal=user.main_goal,
            extra_lines=extra_lines,
            level=user.level,
            level_name=t.get_level_name(user.level),
            xp=user.xp,
            reputation=user.reputation,
            title=t.get_title(user.reputation),
            current_streak=user.current_streak,
            best_streak=user.best_streak,
            quests_done=user.quests_done,
            quests_failed=user.quests_failed,
            reg_date=reg_date,
            achievements_line=ach_line,
        )
    finally:
        db.close()

    target_message = update.message or (update.callback_query.message if update.callback_query else None)
    if not target_message:
        return

    if active_card_info:
        await target_message.reply_photo(
            photo=active_card_info.image_file_id,
            caption=text, parse_mode="Markdown")
    else:
        await target_message.reply_text(text, parse_mode="Markdown")


async def open_profile_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query:
        await query.answer()
    await show_profile(update, context)


async def show_stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """📈 Моя статистика — детальный раздел."""
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.message.reply_text(
                get_locale("en").NOT_REGISTERED, parse_mode="Markdown")
            return
        t = get_locale(user.language_code)

        total     = user.quests_done + user.quests_failed
        rate      = round(user.quests_done / total * 100) if total > 0 else 0
        reg_date  = user.created_at.strftime("%d.%m.%Y")

        # XP до следующего уровня (данные берём из ЛОКАЛИ пользователя,
        # а не всегда из ru.py — раньше тут был захардкожен импорт из ru)
        next_level  = user.level + 1
        xp_needed   = t.XP_PER_LEVEL.get(next_level)
        if xp_needed:
            xp_left = xp_needed - user.xp
            xp_line = t.STATS_XP_LEFT.format(xp=user.xp, next_level=next_level, xp_left=xp_left)
        else:
            xp_line = t.STATS_XP_MAX.format(xp=user.xp)

        # Прогресс до следующего титула по репутации
        next_title_line = ""
        for low, high, title in t.TITLES:
            if user.reputation < low:
                rep_left = low - user.reputation
                next_title_line = t.STATS_NEXT_TITLE.format(title=title, rep_left=rep_left)
                break

        hero_name = user.hero_name
        level = user.level
        level_name = t.get_level_name(user.level)
        reputation = user.reputation
        current_streak = user.current_streak
        best_streak = user.best_streak
        quests_done = user.quests_done
        quests_failed = user.quests_failed
    finally:
        db.close()

    await update.message.reply_text(
        t.STATS_TEXT.format(
            hero_name=hero_name, reg_date=reg_date,
            level=level, level_name=level_name, xp_line=xp_line,
            reputation=reputation, next_title_line=next_title_line,
            current_streak=current_streak, best_streak=best_streak,
            quests_done=quests_done, quests_failed=quests_failed, rate=rate,
        ),
        parse_mode="Markdown",
    )


async def show_leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user or not user.active_guild_id:
            await update.message.reply_text(
                get_locale("en").NOT_IN_GUILD, parse_mode="Markdown")
            return
        t       = get_locale(user.language_code)
        guild   = guild_service.get_guild_by_id(db, user.active_guild_id)
        leaders = user_service.get_guild_leaderboard(db, user.active_guild_id)
    finally:
        db.close()

    if not leaders:
        await update.message.reply_text(t.LEADERBOARD_EMPTY)
        return

    badge = " 🏰" if guild.is_premium else ""
    text  = t.LEADERBOARD_HEADER.format(guild_title=guild.title + badge)

    for i, member in enumerate(leaders[:10], start=1):
        medal   = t.MEDALS.get(i, "▸")
        pm_icon = (member.custom_emoji or "👑") + " " if user_service.is_personal_premium_active(member) else ""
        text += t.LEADERBOARD_ROW.format(
            rank=i, medal=medal,
            hero_name=f"{pm_icon}{member.hero_name}",
            reputation=member.reputation,
            level=member.level,
            title=t.get_title(member.reputation),
        )
    await update.message.reply_text(text, parse_mode="Markdown")


async def show_history(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user or not user.active_guild_id:
            await update.message.reply_text(
                get_locale("en").NOT_IN_GUILD, parse_mode="Markdown")
            return
        t       = get_locale(user.language_code)
        guild   = guild_service.get_guild_by_id(db, user.active_guild_id)
        events  = guild_service.get_guild_history(db, user.active_guild_id, 15)
        members = guild_service.get_guild_members(db, user.active_guild_id)

        owner      = next((m for m in members if m.role == "OWNER"), None)
        admins     = [m for m in members if m.role == "ADMIN"]
        owner_name = owner.user.hero_name if owner else t.NO_OWNER_PLACEHOLDER
        admin_names = [m.user.hero_name for m in admins]
        member_count = len(members)

        events_data = []
        for ev in events:
            hero  = ev.user.hero_name if ev.user else "—"
            quest = ev.quest.title if ev.quest else ""
            dt    = ev.created_at.strftime("%d.%m %H:%M")
            events_data.append((ev.event_type, hero, quest, dt))
    finally:
        db.close()

    header  = t.HISTORY_HEADER.format(guild_title=guild.title)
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
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user or not user.active_guild_id:
            await update.message.reply_text(
                get_locale("en").NOT_IN_GUILD, parse_mode="Markdown")
            return
        t       = get_locale(user.language_code)
        guild   = guild_service.get_guild_by_id(db, user.active_guild_id)
        members = guild_service.get_guild_members(db, user.active_guild_id)

        order = {"OWNER": 0, "ADMIN": 1, "MEMBER": 2}
        ms    = sorted(members,
                       key=lambda m: (order.get(m.role, 3), -m.user.reputation))
        data  = [
            (m.role, m.user.hero_name, user_service.is_personal_premium_active(m.user),
             m.user.custom_emoji, m.user.reputation)
            for m in ms
        ]
        gp    = guild.is_premium
        title = guild.title
    finally:
        db.close()

    badge = " 🏰" if gp else ""
    text  = t.MEMBERS_HEADER.format(guild_title=title + badge)
    ri    = getattr(t, "ROLE_ICONS", {"OWNER": "👑", "ADMIN": "🛡", "MEMBER": "⚔️"})

    for role, hero_name, is_premium, custom_emoji, reputation in data:
        pm   = (custom_emoji or "👑") + " " if is_premium else ""
        text += f"{ri.get(role,'⚔️')} {pm}*{hero_name}* — {t.get_title(reputation)} | {reputation}\n"

    await update.message.reply_text(text, parse_mode="Markdown")


async def show_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        t    = get_locale(user.language_code if user else "en")
    finally:
        db.close()
    await update.message.reply_text(t.HELP_TEXT, parse_mode="Markdown")
