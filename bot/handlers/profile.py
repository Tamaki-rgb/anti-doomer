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
                await target_message.reply_text(get_locale("ru").NOT_REGISTERED, parse_mode="Markdown")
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
                role_line = f"\n🎭 Роль: {ri} {rl}"

        active_title_ut  = get_active_title(db, user.id)
        custom_title_line = ""
        if active_title_ut:
            ti = get_title_info(db, active_title_ut.title_code)
            if ti:
                custom_title_line = f"\n🎖 Титул: *«{ti.name}»*"

        active_card_uc   = get_active_card(db, user.id)
        active_card_info = None
        if active_card_uc:
            active_card_info = get_card_info(db, active_card_uc.card_code)

        premium_line = ""
        if user.is_premium:
            emoji        = user.custom_emoji or "👑"
            premium_line = f"\n{emoji} *Покровитель Авантюристов*"

        note_line = f"\n💬 _{user.personal_note}_" if user.personal_note else ""
        display_name = (
            f"{user.custom_emoji or '👑'} {user.hero_name}"
            if user.is_premium else user.hero_name
        )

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
    finally:
        db.close()

    text = (
        f"👤 *Профиль авантюриста*\n\n"
        f"🗡 Герой: *{display_name}*\n"
        f"🎯 Цель: _{user.main_goal}_"
        f"{custom_title_line}"
        f"{premium_line}"
        f"{note_line}"
        f"{role_line}\n\n"
        f"⭐ Уровень: {user.level} — _{t.get_level_name(user.level)}_\n"
        f"✨ XP: {user.xp}\n"
        f"📊 Репутация: {user.reputation}\n"
        f"🎖 Статус: _{t.get_title(user.reputation)}_\n\n"
        f"🔥 Стрик: {user.current_streak} дней (рекорд: {user.best_streak})\n\n"
        f"✅ Завершено: {user.quests_done}\n"
        f"❌ Провалено: {user.quests_failed}\n"
        f"📅 В гильдии с: {reg_date}\n\n"
        f"{ach_line}"
    )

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
                get_locale("ru").NOT_REGISTERED, parse_mode="Markdown")
            return
        t = get_locale(user.language_code)

        total     = user.quests_done + user.quests_failed
        rate      = round(user.quests_done / total * 100) if total > 0 else 0
        reg_date  = user.created_at.strftime("%d.%m.%Y")

        # XP до следующего уровня
        from bot.locales.ru import XP_PER_LEVEL
        next_level  = user.level + 1
        xp_needed   = XP_PER_LEVEL.get(next_level)
        if xp_needed:
            xp_left    = xp_needed - user.xp
            xp_line    = f"✨ XP: {user.xp} (до {next_level} ур.: ещё {xp_left} XP)"
        else:
            xp_line    = f"✨ XP: {user.xp} (максимальный уровень!)"

        # Прогресс до следующего титула по репутации
        from bot.locales.ru import TITLES
        next_title_line = ""
        for low, high, title in TITLES:
            if user.reputation < low:
                rep_left = low - user.reputation
                next_title_line = f"\n🎖 До «{title}»: ещё {rep_left} очков"
                break
    finally:
        db.close()

    await update.message.reply_text(
        f"📈 *Моя статистика*\n\n"
        f"🗡 Герой: *{user.hero_name}*\n"
        f"📅 В гильдии с: {reg_date}\n\n"
        f"⭐ Уровень: {user.level} — _{t.get_level_name(user.level)}_\n"
        f"{xp_line}\n"
        f"📊 Репутация: {user.reputation}"
        f"{next_title_line}\n\n"
        f"🔥 Текущий стрик: {user.current_streak} дней\n"
        f"🏆 Рекордный стрик: {user.best_streak} дней\n\n"
        f"✅ Выполнено квестов: {user.quests_done}\n"
        f"❌ Провалено: {user.quests_failed}\n"
        f"📈 Процент успеха: *{rate}%*",
        parse_mode="Markdown",
    )


async def show_leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user or not user.active_guild_id:
            await update.message.reply_text(
                get_locale("ru").NOT_IN_GUILD, parse_mode="Markdown")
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
        pm_icon = (member.custom_emoji or "👑") + " " if member.is_premium else ""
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
                get_locale("ru").NOT_IN_GUILD, parse_mode="Markdown")
            return
        t       = get_locale(user.language_code)
        guild   = guild_service.get_guild_by_id(db, user.active_guild_id)
        events  = guild_service.get_guild_history(db, user.active_guild_id, 15)
        members = guild_service.get_guild_members(db, user.active_guild_id)

        owner      = next((m for m in members if m.role == "OWNER"), None)
        admins     = [m for m in members if m.role == "ADMIN"]
        owner_name = owner.user.hero_name if owner else "—"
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

    header  = f"📖 *История гильдии «{guild.title}»*\n\n"
    header += "👥 *Состав:*\n"
    header += f"  👑 {owner_name} — Владелец\n"
    for name in admin_names:
        header += f"  🛡 {name} — Администратор\n"
    header += f"  ⚔️ Участников: {member_count}\n\n"
    header += "─────────────────\n\n"

    if not events_data:
        await update.message.reply_text(header + t.HISTORY_EMPTY, parse_mode="Markdown")
        return

    text = header
    for ev_type, hero_name, quest_title, date_str in events_data:
        tmpl = t.HISTORY_EVENT_TEMPLATES.get(ev_type, "▸ Событие")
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
                get_locale("ru").NOT_IN_GUILD, parse_mode="Markdown")
            return
        t       = get_locale(user.language_code)
        guild   = guild_service.get_guild_by_id(db, user.active_guild_id)
        members = guild_service.get_guild_members(db, user.active_guild_id)

        order = {"OWNER": 0, "ADMIN": 1, "MEMBER": 2}
        ms    = sorted(members,
                       key=lambda m: (order.get(m.role, 3), -m.user.reputation))
        data  = [
            (m.role, m.user.hero_name, m.user.is_premium,
             m.user.custom_emoji, m.user.reputation)
            for m in ms
        ]
        gp    = guild.is_premium
        title = guild.title
    finally:
        db.close()

    badge = " 🏰" if gp else ""
    text  = f"⚔️ *Состав гильдии «{title}{badge}»*\n\n"
    ri    = getattr(t, "ROLE_ICONS", {"OWNER": "👑", "ADMIN": "🛡", "MEMBER": "⚔️"})

    for role, hero_name, is_premium, custom_emoji, reputation in data:
        pm   = (custom_emoji or "👑") + " " if is_premium else ""
        text += f"{ri.get(role,'⚔️')} {pm}*{hero_name}* — {t.get_title(reputation)} | {reputation}\n"

    await update.message.reply_text(text, parse_mode="Markdown")


async def show_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        t    = get_locale(user.language_code if user else "ru")
    finally:
        db.close()
    await update.message.reply_text(t.HELP_TEXT, parse_mode="Markdown")
