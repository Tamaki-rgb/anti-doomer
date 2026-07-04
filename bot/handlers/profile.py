from telegram import Update
from telegram.ext import ContextTypes
from db.session import get_session
from bot.services import user_service, guild_service
from bot.services.achievement_service import get_user_achievements
from bot.services.title_service import get_active_title, get_title_info, get_active_card, get_card_info
from bot.locales import get_locale


async def show_profile(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user:
            await update.message.reply_text(
                get_locale("ru").NOT_REGISTERED, parse_mode="Markdown")
            return
        t = get_locale(user.language_code)
        achievements = get_user_achievements(db, user.id)

        # Роль в активной гильдии
        role_line = ""
        if user.active_guild_id:
            membership = user_service.get_membership(db, user.id, user.active_guild_id)
            if membership:
                role_icon = getattr(t, "ROLE_ICONS", {}).get(membership.role, "⚔️")
                role_label = t.ROLE_LABELS.get(membership.role, "")
                role_line = f"\n🎭 Роль: {role_icon} {role_label}"

        # Активный кастомный титул
        active_title_ut = get_active_title(db, user.id)
        custom_title_line = ""
        if active_title_ut:
            title_info = get_title_info(db, active_title_ut.title_code)
            if title_info:
                custom_title_line = f"\n🎖 Титул: *«{title_info.name}»*"

        # Активная карточка
        active_card_uc = get_active_card(db, user.id)
        active_card_info = None
        if active_card_uc:
            active_card_info = get_card_info(db, active_card_uc.card_code)

        # Premium-косметика
        premium_line = ""
        if user.is_premium:
            emoji_icon = user.custom_emoji or "👑"
            premium_line = f"\n{emoji_icon} *Покровитель Авантюристов*"

        # Личная заметка
        note_line = ""
        if user.personal_note:
            note_line = f"\n💬 _{user.personal_note}_"

        # Имя с emoji если Premium
        display_name = user.hero_name
        if user.is_premium:
            emoji = user.custom_emoji or "👑"
            display_name = f"{emoji} {user.hero_name}"

    finally:
        db.close()

    if achievements:
        icons = " ".join(
            t.ACHIEVEMENTS_CATALOG[a.code]["icon"]
            for a in achievements
            if a.code in t.ACHIEVEMENTS_CATALOG
        )
        achievements_line = t.ACHIEVEMENTS_LINE.format(achievements=icons)
    else:
        achievements_line = t.NO_ACHIEVEMENTS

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
        f"❌ Провалено: {user.quests_failed}\n\n"
        f"{achievements_line}"
    )

    # Если есть активная карточка — отправляем как фото с подписью
    if active_card_info:
        await update.message.reply_photo(
            photo=active_card_info.image_file_id,
            caption=text,
            parse_mode="Markdown",
        )
    else:
        await update.message.reply_text(text, parse_mode="Markdown")


async def show_leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        if not user or not user.active_guild_id:
            await update.message.reply_text(
                get_locale("ru").NOT_IN_GUILD, parse_mode="Markdown")
            return
        t = get_locale(user.language_code)
        guild   = guild_service.get_guild_by_id(db, user.active_guild_id)
        leaders = user_service.get_guild_leaderboard(db, user.active_guild_id)
    finally:
        db.close()

    if not leaders:
        await update.message.reply_text(t.LEADERBOARD_EMPTY)
        return

    guild_badge = " 🏰" if guild.is_premium else ""
    text = t.LEADERBOARD_HEADER.format(guild_title=guild.title + guild_badge)

    for i, member in enumerate(leaders[:10], start=1):
        medal = t.MEDALS.get(i, "▸")
        # Premium значок
        if member.is_premium:
            emoji = member.custom_emoji or "👑"
            name_display = f"{emoji} {member.hero_name}"
        else:
            name_display = member.hero_name
        text += t.LEADERBOARD_ROW.format(
            rank=i, medal=medal,
            hero_name=name_display,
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
        t = get_locale(user.language_code)
        guild   = guild_service.get_guild_by_id(db, user.active_guild_id)
        events  = guild_service.get_guild_history(db, user.active_guild_id, limit=15)
        members = guild_service.get_guild_members(db, user.active_guild_id)

        owner  = next((m for m in members if m.role == "OWNER"), None)
        admins = [m for m in members if m.role == "ADMIN"]

        # Собираем данные ДО закрытия сессии
        owner_name  = owner.user.hero_name if owner else "—"
        admin_names = [m.user.hero_name for m in admins]
        member_count = len(members)

        events_data = []
        for event in events:
            hero  = event.user.hero_name if event.user else "—"
            quest = event.quest.title if event.quest else ""
            dt    = event.created_at.strftime("%d.%m %H:%M")
            events_data.append((event.event_type, hero, quest, dt))
    finally:
        db.close()

    header = f"📖 *История гильдии «{guild.title}»*\n\n"
    header += "👥 *Состав:*\n"
    header += f"  👑 {owner_name} — Владелец\n"
    for name in admin_names:
        header += f"  🛡 {name} — Администратор\n"
    header += f"  ⚔️ Участников всего: {member_count}\n\n"
    header += "─────────────────\n\n"

    if not events_data:
        await update.message.reply_text(
            header + t.HISTORY_EMPTY, parse_mode="Markdown")
        return

    text = header
    for event_type, hero_name, quest_title, date_str in events_data:
        template = t.HISTORY_EVENT_TEMPLATES.get(event_type, "▸ Событие")
        try:
            line = template.format(hero_name=hero_name, quest_title=quest_title)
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
        t = get_locale(user.language_code)
        guild   = guild_service.get_guild_by_id(db, user.active_guild_id)
        members = guild_service.get_guild_members(db, user.active_guild_id)

        # Собираем данные ДО закрытия сессии
        order = {"OWNER": 0, "ADMIN": 1, "MEMBER": 2}
        members_sorted = sorted(members, key=lambda m: (order.get(m.role, 3), -m.user.reputation))
        members_data = [
            (m.role, m.user.hero_name, m.user.is_premium,
             m.user.custom_emoji, m.user.reputation)
            for m in members_sorted
        ]
        guild_premium = guild.is_premium
        guild_title   = guild.title
    finally:
        db.close()

    guild_badge = " 🏰" if guild_premium else ""
    text = f"⚔️ *Состав гильдии «{guild_title}{guild_badge}»*\n\n"

    role_icons = getattr(t, "ROLE_ICONS", {"OWNER": "👑", "ADMIN": "🛡", "MEMBER": "⚔️"})

    for role, hero_name, is_premium, custom_emoji, reputation in members_data:
        role_icon    = role_icons.get(role, "⚔️")
        premium_icon = (custom_emoji or "👑") + " " if is_premium else ""
        title_str    = t.get_title(reputation)
        text += f"{role_icon} {premium_icon}*{hero_name}* — {title_str} | {reputation} очков\n"

    await update.message.reply_text(text, parse_mode="Markdown")


async def show_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    db = get_session()
    try:
        user = user_service.get_user_by_telegram_id(db, update.effective_user.id)
        t = get_locale(user.language_code if user else "ru")
    finally:
        db.close()
    await update.message.reply_text(t.HELP_TEXT, parse_mode="Markdown")
