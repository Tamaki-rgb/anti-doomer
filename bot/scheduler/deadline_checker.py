import logging
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from db.session import get_session
from bot.services import quest_service, user_service, guild_service
from bot.locales import get_locale
from bot.config import TIMEZONE

logger = logging.getLogger(__name__)


def get_scheduler_timezone():
    """
    Явная таймзона из конфига (bot.config.TIMEZONE / ENV TIMEZONE).
    Раньше здесь бралась таймзона ОС на момент старта процесса
    (datetime.now().astimezone().tzinfo) — в Docker-контейнере это
    почти всегда UTC, из-за чего cron "hour=9" фактически срабатывал
    в 9:00 UTC, т.е. в 14:00 по Алматы (UTC+5). Если указать
    некорректное имя таймзоны в ENV — падаем с понятной ошибкой
    при старте, а не тихо уезжаем на UTC.
    """
    try:
        return ZoneInfo(TIMEZONE)
    except Exception as e:
        raise RuntimeError(
            f"Некорректная таймзона TIMEZONE={TIMEZONE!r}. "
            f"Ожидается имя из базы IANA, например 'Asia/Almaty' "
            f"или 'Europe/Moscow'. Исходная ошибка: {e}"
        ) from e


async def check_deadlines(app: Application) -> None:
    db = get_session()
    try:
        overdue = quest_service.get_overdue_unnotified(db)
        for quest in overdue:
            user = quest.user
            t = get_locale(user.language_code)
            keyboard = InlineKeyboardMarkup([[
                InlineKeyboardButton("✅ Квест завершён", callback_data=f"quest_done:{quest.id}"),
                InlineKeyboardButton("❌ Провалено",      callback_data=f"quest_fail:{quest.id}"),
            ]])
            try:
                await app.bot.send_message(
                    chat_id=user.telegram_user_id,
                    text=t.QUEST_DEADLINE_NOTIFICATION.format(quest_title=quest.title),
                    parse_mode="Markdown",
                    reply_markup=keyboard,
                )
                quest_service.mark_notified(db, quest)
            except Exception as e:
                logger.warning(f"Deadline notify error {user.telegram_user_id}: {e}")
    finally:
        db.close()


async def check_reminders(app: Application) -> None:
    db = get_session()
    now = datetime.now()
    try:
        from db.models.quest import Quest as QuestModel
        for hours, attr in [(24, "QUEST_REMINDER_24H"), (1, "QUEST_REMINDER_1H")]:
            window_start = now + timedelta(hours=hours) - timedelta(minutes=5)
            window_end   = now + timedelta(hours=hours) + timedelta(minutes=5)
            quests = db.query(QuestModel).filter(
                QuestModel.status == "active",
                QuestModel.deadline >= window_start,
                QuestModel.deadline <= window_end,
            ).all()
            for quest in quests:
                user = quest.user
                t = get_locale(user.language_code)
                text = getattr(t, attr).format(quest_title=quest.title)
                try:
                    await app.bot.send_message(
                        chat_id=user.telegram_user_id,
                        text=text,
                        parse_mode="Markdown",
                    )
                except Exception as e:
                    logger.warning(f"Reminder error {user.telegram_user_id}: {e}")
    finally:
        db.close()


async def send_daily_checkin(app: Application) -> None:
    db = get_session()
    try:
        guilds = guild_service.get_all_guilds(db)
        for guild in guilds:
            try:
                await app.bot.send_message(
                    chat_id=guild.telegram_chat_id,
                    text=get_locale("ru").GROUP_DAILY_CHECKIN,
                    parse_mode="Markdown",
                )
            except Exception as e:
                logger.warning(f"Daily checkin error {guild.telegram_chat_id}: {e}")
    finally:
        db.close()


async def send_weekly_report(app: Application) -> None:
    db = get_session()
    try:
        guilds = guild_service.get_all_guilds(db)
        for guild in guilds:
            members   = user_service.get_guild_leaderboard(db, guild.id)
            completed = quest_service.get_weekly_completed(db, guild.id)
            if not members or not completed:
                continue
            hero_week   = members[0]
            streak_hero = max(members, key=lambda u: u.current_streak)
            active_hero = max(members, key=lambda u: u.quests_done)
            try:
                await app.bot.send_message(
                    chat_id=guild.telegram_chat_id,
                    text=get_locale("ru").GROUP_WEEKLY_REPORT.format(
                        guild_title=guild.title,
                        hero_week=hero_week.hero_name,
                        points_week=hero_week.reputation,
                        streak_hero=streak_hero.hero_name,
                        streak=streak_hero.current_streak,
                        active_hero=active_hero.hero_name,
                        quests_count=active_hero.quests_done,
                        total_quests=len(completed),
                    ),
                    parse_mode="Markdown",
                )
            except Exception as e:
                logger.warning(f"Weekly report error {guild.telegram_chat_id}: {e}")
    finally:
        db.close()


async def check_premium_expiry(app: Application) -> None:
    """
    Раз в день:
    1) напоминает пользователям, у которых личный Premium истекает
       в течение ближайших 3 дней (и ещё не предупреждали);
    2) автоматически снимает Premium (is_premium=False) у тех, у кого
       срок уже истёк, и уведомляет об этом.
    """
    db = get_session()
    try:
        expiring = user_service.get_expiring_premium_users(db, within_days=3)
        for user in expiring:
            t = get_locale(user.language_code)
            until_str = user.premium_until.strftime("%d.%m.%Y")
            try:
                await app.bot.send_message(
                    chat_id=user.telegram_user_id,
                    text=t.PERSONAL_PREMIUM_EXPIRING_SOON.format(until=until_str),
                    parse_mode="Markdown",
                )
                user_service.mark_premium_expiry_notified(db, user)
            except Exception as e:
                logger.warning(f"Premium expiry warning error {user.telegram_user_id}: {e}")

        expired = user_service.get_expired_premium_users(db)
        for user in expired:
            t = get_locale(user.language_code)
            telegram_user_id = user.telegram_user_id
            user_service.revoke_personal_premium(db, user)
            try:
                await app.bot.send_message(
                    chat_id=telegram_user_id,
                    text=t.PERSONAL_PREMIUM_EXPIRED,
                    parse_mode="Markdown",
                )
            except Exception as e:
                logger.warning(f"Premium expired notify error {telegram_user_id}: {e}")
    finally:
        db.close()


async def send_inactive_reminder(app: Application) -> None:
    db = get_session()
    try:
        from db.models.user import User
        from datetime import date
        three_days_ago = date.today() - timedelta(days=3)
        inactive = db.query(User).filter(
            User.last_completed_date <= three_days_ago,
            User.active_guild_id.isnot(None),
        ).all()
        for user in inactive:
            t = get_locale(user.language_code)
            try:
                await app.bot.send_message(
                    chat_id=user.telegram_user_id,
                    text=(
                        f"⚔️ *{user.hero_name}*, гильдия скучает по тебе!\n\n"
                        f"Ты не выполнял квесты уже несколько дней.\n"
                        f"Твой стрик ждёт восстановления. Возвращайся! 💪"
                    ),
                    parse_mode="Markdown",
                )
            except Exception as e:
                logger.warning(f"Inactive reminder error {user.telegram_user_id}: {e}")
    finally:
        db.close()


def start_scheduler(app: Application) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(timezone=get_scheduler_timezone())
    scheduler.add_job(check_deadlines,       "interval", minutes=1,   args=[app], id="deadline_checker")
    scheduler.add_job(check_reminders,       "interval", minutes=5,   args=[app], id="reminder_checker")
    scheduler.add_job(send_daily_checkin,    "cron", hour=9,  minute=0, args=[app], id="daily_checkin")
    scheduler.add_job(send_weekly_report,    "cron", day_of_week="mon", hour=10, minute=0, args=[app], id="weekly_report")
    scheduler.add_job(send_inactive_reminder,"cron", hour=18, minute=0, args=[app], id="inactive_reminder")
    scheduler.add_job(check_premium_expiry,  "cron", hour=10, minute=30, args=[app], id="premium_expiry_checker")
    scheduler.start()
    logger.info("Планировщик V3 запущен.")
    return scheduler
