"""
Планировщик фоновых задач: проверка дедлайнов, напоминания, ежедневный
чек-ин, еженедельный отчёт, истечение Premium, напоминание неактивным.

Логика та же, что в оригинале (включая уже исправленный ранее баг с
таймзоной ОС вместо явного `TIMEZONE` из конфига — сохранён как есть,
это было верное решение). Отличие — session_scope() вместо get_session()
и прямые запросы вынесены в quest_service/user_service.
"""
from __future__ import annotations

import asyncio
import logging
import zlib
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import text
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application
from apscheduler.events import EVENT_JOB_ERROR, EVENT_JOB_MISSED
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.bot.keyboards.commitments import build_checkin_keyboard
from app.bot.announce import announce_release
from app.bot.locales import get_locale
from app.bot.texts import nudge
from app.config import TIMEZONE, today_local
from app.db.session import session_scope
from app.domain import balance
from app.services import commitment_service, guild_service, quest_service, stats_service, user_service

logger = logging.getLogger(__name__)

# Пауза между сообщениями в циклах массовой рассылки (чек-ины, отчёты,
# напоминания). На маленьком сервере (1 CPU) резкая пачка из десятков/сотен
# send_message подряд без паузы: 1) рискует упереться в лимиты Telegram
# (~30 msg/sec), 2) создаёт заметный пик нагрузки на единственном ядре.
# Значение специально небольшое — сотни пользователей всё равно рассылаются
# за секунды, а не минуты.
_BROADCAST_THROTTLE_SECONDS = 0.05


def _advisory_lock_key(job_name: str) -> int:
    return zlib.crc32(job_name.encode("utf-8"))


def _try_advisory_lock(db, job_name: str) -> bool:
    """Acquire a PostgreSQL advisory lock; SQLite tests use a no-op."""
    bind = getattr(db, "bind", None)
    if bind is None or bind.dialect.name != "postgresql":
        return True

    try:
        acquired = bool(
            db.execute(
                text("SELECT pg_try_advisory_lock(:key)"),
                {"key": _advisory_lock_key(job_name)},
            ).scalar()
        )
    except Exception:
        logger.exception("Не удалось взять advisory lock для %s", job_name)
        return False

    if not acquired:
        logger.warning("Пропускаю %s: advisory lock уже удерживается другим процессом.", job_name)
    return acquired


def _release_advisory_lock(db, job_name: str) -> None:
    bind = getattr(db, "bind", None)
    if bind is None or bind.dialect.name != "postgresql":
        return

    try:
        db.execute(
            text("SELECT pg_advisory_unlock(:key)"),
            {"key": _advisory_lock_key(job_name)},
        )
    except Exception:
        logger.exception("Не удалось отпустить advisory lock для %s", job_name)


def get_scheduler_timezone() -> ZoneInfo:
    """
    Явная таймзона из конфига, а не таймзона ОС на момент старта процесса
    (в Docker-контейнере это почти всегда UTC — cron "hour=9" срабатывал бы
    в 9:00 UTC, т.е. в 14:00 по Алматы). Некорректное имя в ENV — падаем с
    понятной ошибкой при старте, а не тихо уезжаем на UTC.
    """
    try:
        return ZoneInfo(TIMEZONE)
    except Exception as e:
        raise RuntimeError(
            f"Некорректная таймзона TIMEZONE={TIMEZONE!r}. Ожидается имя из базы IANA, "
            f"например 'Asia/Almaty' или 'Europe/Moscow'. Исходная ошибка: {e}"
        ) from e


HEARTBEAT_PATH = "/tmp/bot_heartbeat"


def _write_heartbeat() -> None:
    """
    Для Docker healthcheck (см. docker-compose.yml) — без этого Docker видит
    только "процесс жив", а не "event loop реально обрабатывает джобы".
    Зависший (но не упавший) бот раньше не перезапускался автоматически.
    check_deadlines — самая частая джоба (раз в минуту), поэтому свежесть
    этого файла — надёжный прокси для "планировщик реально тикает".
    """
    try:
        with open(HEARTBEAT_PATH, "w") as f:
            f.write(datetime.now().isoformat())
    except OSError:
        pass  # не критично — не должно ронять саму джобу


async def check_deadlines(app: Application) -> None:
    _write_heartbeat()
    with session_scope() as db:
        overdue = quest_service.get_overdue_unnotified(db)
        notifications = []
        for quest in overdue:
            user = quest.user
            t = get_locale(user.language_code)
            notifications.append((user.telegram_user_id, t.QUEST_DEADLINE_NOTIFICATION.format(quest_title=quest.title), quest.id))
            quest_service.mark_notified(db, quest)

    for chat_id, text, quest_id in notifications:
        keyboard = InlineKeyboardMarkup([[
            InlineKeyboardButton("✅ Квест завершён", callback_data=f"quest_done:{quest_id}"),
            InlineKeyboardButton("❌ Провалено", callback_data=f"quest_fail:{quest_id}"),
        ]])
        try:
            await app.bot.send_message(chat_id=chat_id, text=text, parse_mode="Markdown", reply_markup=keyboard)
        except Exception as e:
            logger.warning("Deadline notify error %s: %s", chat_id, e)
        await asyncio.sleep(_BROADCAST_THROTTLE_SECONDS)


async def check_reminders(app: Application) -> None:
    now = datetime.now()
    notifications = []
    with session_scope() as db:
        for hours, attr in [(24, "QUEST_REMINDER_24H"), (1, "QUEST_REMINDER_1H")]:
            window_start = now + timedelta(hours=hours) - timedelta(minutes=5)
            window_end = now + timedelta(hours=hours) + timedelta(minutes=5)
            for quest in quest_service.get_quests_in_deadline_window(db, window_start, window_end):
                user = quest.user
                t = get_locale(user.language_code)
                text = getattr(t, attr).format(quest_title=quest.title)
                notifications.append((user.telegram_user_id, text))

    for chat_id, text in notifications:
        try:
            await app.bot.send_message(chat_id=chat_id, text=text, parse_mode="Markdown")
        except Exception as e:
            logger.warning("Reminder error %s: %s", chat_id, e)
        await asyncio.sleep(_BROADCAST_THROTTLE_SECONDS)


async def send_daily_checkin(app: Application) -> None:
    with session_scope() as db:
        chat_ids = [g.telegram_chat_id for g in guild_service.get_all_guilds(db)]

    text = get_locale("ru").GROUP_DAILY_CHECKIN
    for chat_id in chat_ids:
        try:
            await app.bot.send_message(chat_id=chat_id, text=text, parse_mode="Markdown")
        except Exception as e:
            logger.warning("Daily checkin error %s: %s", chat_id, e)
        await asyncio.sleep(_BROADCAST_THROTTLE_SECONDS)


async def send_weekly_report(app: Application) -> None:
    reports = []
    with session_scope() as db:
        for guild in guild_service.get_all_guilds(db):
            members = user_service.get_guild_leaderboard(db, guild.id)
            completed = quest_service.get_weekly_completed(db, guild.id)
            if not members or not completed:
                continue
            hero_week = members[0]
            streak_hero = max(members, key=lambda u: u.current_streak)
            active_hero = max(members, key=lambda u: u.quests_done)
            reports.append(dict(
                chat_id=guild.telegram_chat_id, guild_title=guild.title,
                hero_week=hero_week.hero_name, points_week=hero_week.reputation,
                streak_hero=streak_hero.hero_name, streak=streak_hero.current_streak,
                active_hero=active_hero.hero_name, quests_count=active_hero.quests_done,
                total_quests=len(completed),
            ))

    t = get_locale("ru")
    for r in reports:
        try:
            await app.bot.send_message(chat_id=r["chat_id"], text=t.GROUP_WEEKLY_REPORT.format(**r), parse_mode="Markdown")
        except Exception as e:
            logger.warning("Weekly report error %s: %s", r["chat_id"], e)
        await asyncio.sleep(_BROADCAST_THROTTLE_SECONDS)


async def check_premium_expiry(app: Application) -> None:
    """
    Раз в день: напоминания за 3/2/1 день до истечения (см.
    balance.PREMIUM_REMINDER_DAYS) — и для Personal, и для Guild Premium
    (раньше Guild Premium вообще не проверялся на истечение — найденный баг,
    is_premium оставался True навсегда). Затем автосброс тем, у кого срок
    уже истёк, с полной очисткой бонусов — см.
    user_service.revoke_personal_premium/guild_service.revoke_guild_premium.
    """
    reminders: list[tuple[int, str]] = []
    expired: list[tuple[int, str]] = []

    with session_scope() as db:
        for days_before in balance.PREMIUM_REMINDER_DAYS:
            for user in user_service.get_users_with_premium_expiring_in(db, days_before):
                t = get_locale(user.language_code)
                until_str = user.premium_until.strftime("%d.%m.%Y")
                reminders.append((
                    user.telegram_user_id,
                    t.PERSONAL_PREMIUM_EXPIRING_IN_DAYS.format(days=days_before, until=until_str),
                ))
            for guild in guild_service.get_guilds_with_premium_expiring_in(db, days_before):
                t = get_locale("ru")  # у гильдии нет своего языка — общегильдийные сообщения всегда на "ru", см. GROUP_DAILY_CHECKIN
                until_str = guild.premium_until.strftime("%d.%m.%Y")
                reminders.append((
                    guild.telegram_chat_id,
                    t.GUILD_PREMIUM_EXPIRING_IN_DAYS.format(days=days_before, guild_title=guild.title, until=until_str),
                ))

        for user in user_service.get_expired_premium_users(db):
            t = get_locale(user.language_code)
            expired.append((user.telegram_user_id, t.PERSONAL_PREMIUM_EXPIRED))
            user_service.revoke_personal_premium(db, user)

        for guild in guild_service.get_expired_guilds(db):
            t = get_locale("ru")
            expired.append((guild.telegram_chat_id, t.GUILD_PREMIUM_EXPIRED.format(guild_title=guild.title)))
            guild_service.revoke_guild_premium(db, guild)

    for chat_id, text in reminders + expired:
        try:
            await app.bot.send_message(chat_id=chat_id, text=text, parse_mode="Markdown")
        except Exception as e:
            logger.warning("Premium expiry notify error %s: %s", chat_id, e)
        await asyncio.sleep(_BROADCAST_THROTTLE_SECONDS)


async def send_inactive_reminder(app: Application) -> None:
    with session_scope() as db:
        notifications = [
            (u.telegram_user_id, u.hero_name, u.main_goal, u.language_code)
            for u in stats_service.get_users_to_nudge(db)
        ]

    for chat_id, hero_name, goal, lang in notifications:
        t = get_locale(lang)
        keyboard = InlineKeyboardMarkup([[InlineKeyboardButton(t.CREATE_QUEST_BTN, callback_data="menu:new_quest")]])
        try:
            # без parse_mode: имя и цель — пользовательский текст
            await app.bot.send_message(chat_id=chat_id, text=nudge(lang, hero_name, goal), reply_markup=keyboard)
        except Exception as e:
            logger.warning("Inactive reminder error %s: %s", chat_id, e)
        await asyncio.sleep(_BROADCAST_THROTTLE_SECONDS)


async def send_commitment_checkins(app: Application) -> None:
    """
    Ежедневно в balance.COMMITMENT_CHECKIN_HOUR:00 — для КАЖДОГО активного
    обязательства КАЖДОГО пользователя создаёт сегодняшний PENDING-лог (если
    его ещё нет) и шлёт вопрос Да/Нет/Напомнить в личку (см. диалог с
    пользователем — чек-ин в личку, короткое групповое уведомление уже после
    ответа, в commitments.py::commitment_answer_callback).

    Известное ограничение: единое время для всех (не персональное) — принятое
    решение ради нагрузки на сервер, см. PROGRESS.md.
    """
    from app.domain.enums import CommitmentLogStatus

    notifications = []
    with session_scope() as db:
        for commitment in commitment_service.get_all_active_commitments_for_checkin(db):
            log = commitment_service.create_pending_log(db, commitment.id)
            if log is None:
                continue  # лог на сегодня уже существует — джоба уже отработала
            user = user_service.get_user_by_id(db, commitment.user_id)
            if not user:
                continue
            notifications.append((user.telegram_user_id, user.language_code, commitment.id, commitment.title))

    for telegram_user_id, lang, commitment_id, title in notifications:
        t = get_locale(lang)
        keyboard = build_checkin_keyboard(commitment_id, today_local(), t, with_snooze=True)
        try:
            await app.bot.send_message(
                chat_id=telegram_user_id, text=t.COMMIT_CHECKIN_QUESTION.format(title=title),
                parse_mode="Markdown", reply_markup=keyboard,
            )
        except Exception as e:
            logger.warning("Commitment checkin error %s: %s", telegram_user_id, e)
        await asyncio.sleep(_BROADCAST_THROTTLE_SECONDS)


async def commitment_midnight_sweep(app: Application) -> None:
    """
    Полночь: любое обязательство, на которое так и не ответили сегодня,
    молча переводится в "нет" и теряет стрик (см.
    commitment_service.sweep_expired_pending), но теперь ещё и уведомляет
    пользователя в личку — по явному решению продукта отказались от прежней
    "тихой" философии именно для этого случая (сам факт неответа = осознанный
    пропуск, в отличие от честного "Нет").

    Перед сбросом сначала применяются стрик-фризы (см.
    commitment_service.apply_streak_freezes) — если у пользователя есть
    доступный фриз, его стрик в эту ночь не сбрасывается, а уведомление
    отличается от обычного "стрик сгорел".

    Вся функция обёрнута в PostgreSQL advisory lock (см. _MIDNIGHT_SWEEP_LOCK_KEY
    выше) — если лок уже занят другим живым процессом, эта копия джобы
    просто тихо выходит, не трогая данные и не отправляя сообщений. Лок
    привязан к конкретному соединению с БД и автоматически освобождается
    Postgres при обрыве соединения — зависший/убитый процесс не заблокирует
    джобу навсегда даже без явного unlock.
    """
    freeze_notifications = []
    reset_notifications = []
    with session_scope() as lock_db:
        if not _try_advisory_lock(lock_db, "commitment_midnight_sweep"):
            return
        try:
            with session_scope() as db:
                frozen = commitment_service.apply_streak_freezes(db)
                for commitment in frozen:
                    user = user_service.get_user_by_id(db, commitment.user_id)
                    if not user:
                        continue
                    freeze_notifications.append((user.telegram_user_id, user.language_code, commitment.title, commitment.current_streak))

                affected = commitment_service.sweep_expired_pending(db)
                for commitment in affected:
                    user = user_service.get_user_by_id(db, commitment.user_id)
                    if not user:
                        continue
                    reset_notifications.append((user.telegram_user_id, user.language_code, commitment.title))
        finally:
            _release_advisory_lock(lock_db, "commitment_midnight_sweep")

    for telegram_user_id, lang, title, streak in freeze_notifications:
        t = get_locale(lang)
        try:
            await app.bot.send_message(
                chat_id=telegram_user_id,
                text=t.COMMIT_STREAK_FREEZE_USED_MSG.format(title=title, streak=streak),
                parse_mode="Markdown",
            )
        except Exception as e:
            logger.warning("Streak freeze notify error %s: %s", telegram_user_id, e)
        await asyncio.sleep(_BROADCAST_THROTTLE_SECONDS)

    for telegram_user_id, lang, title in reset_notifications:
        t = get_locale(lang)
        try:
            await app.bot.send_message(
                chat_id=telegram_user_id, text=t.COMMIT_MISSED_MIDNIGHT_MSG.format(title=title),
                parse_mode="Markdown",
            )
        except Exception as e:
            logger.warning("Midnight sweep notify error %s: %s", telegram_user_id, e)
        await asyncio.sleep(_BROADCAST_THROTTLE_SECONDS)

    if freeze_notifications:
        logger.info("Полуночный sweep: %d стриков защищено фризом.", len(freeze_notifications))
    if reset_notifications:
        logger.info("Полуночный sweep обязательств: сброшено %d стриков (не отвечено вовремя).", len(reset_notifications))


async def recover_snoozed_reminders(app: Application) -> None:
    """
    Вызывается один раз при старте бота (см. start_scheduler ниже). Чинит
    баг: одноразовая джоба "напомнить через час" после нажатия "Напомнить
    позже" живёт только в памяти процесса (apscheduler без persistent
    jobstore, см. _schedule_snooze_reminder в commitments.py) — если бот
    перезапускался (деплой/падение) до её срабатывания, напоминание исчезало
    без следа и пользователь никогда не получал обещанный повторный вопрос.

    Здесь при каждом старте бота досылаем такой вопрос сразу — без исходной
    точности "через час" (см. commitment_service.get_snoozed_pending_today),
    но гарантированно, вместо того чтобы полагаться на джобу, которая могла
    не пережить рестарт.
    """
    from app.domain.enums import CommitmentLogStatus

    notifications = []
    with session_scope() as db:
        for commitment in commitment_service.get_snoozed_pending_today(db):
            user = user_service.get_user_by_id(db, commitment.user_id)
            if not user:
                continue
            log = commitment_service.get_today_log(db, commitment.id, today=today_local())
            if log:
                commitment_service.mark_snooze_reminder_sent(db, log)
            notifications.append((user.telegram_user_id, user.language_code, commitment.id, commitment.title))

    for telegram_user_id, lang, commitment_id, title in notifications:
        t = get_locale(lang)
        keyboard = build_checkin_keyboard(commitment_id, today_local(), t, with_snooze=False)
        try:
            await app.bot.send_message(
                chat_id=telegram_user_id, text=t.COMMIT_SNOOZE_REMINDER_QUESTION.format(title=title),
                parse_mode="Markdown", reply_markup=keyboard,
            )
        except Exception as e:
            logger.warning("Snooze recovery notify error %s: %s", telegram_user_id, e)
        await asyncio.sleep(_BROADCAST_THROTTLE_SECONDS)

    if notifications:
        logger.info("Восстановлено %d отложенных напоминаний после рестарта бота.", len(notifications))


def _log_job_error(event) -> None:
    """
    Без этого слушателя необработанное исключение внутри джобы (например,
    ошибка запроса к БД до входа в try/except у send_message) просто не
    попадало в наши логи содержательно — теперь любая падающая джоба видна
    явно, с исходным traceback.
    """
    logger.error("Джоба планировщика '%s' упала с ошибкой", event.job_id, exc_info=event.exception)


def _log_job_missed(event) -> None:
    """
    НАЙДЕННЫЙ КОРНЕВОЙ БАГ: без job_defaults={"misfire_grace_time": ...}
    APScheduler использует дефолт в 1 СЕКУНДУ — если event loop бота занят
    хоть чуть дольше ровно в момент срабатывания джобы (что на реальном
    сервере под нагрузкой случается регулярно), джоба тихо пропускается
    целиком, без исключения, без записи в логах. Это била ПО ВСЕМ джобам —
    включая напоминание "напомнить позже" и полуночный sweep обязательств,
    не только по снузу, как казалось раньше. Теперь grace time щедрый (см.
    start_scheduler), а этот слушатель на будущее — чтобы пропуск джобы был
    виден в логах, а не оставался незамеченным.
    """
    logger.warning("Джоба планировщика '%s' ПРОПУЩЕНА (misfire) на %s", event.job_id, event.scheduled_run_time)


def start_scheduler(app: Application) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(
        timezone=get_scheduler_timezone(),
        # 6 часов — с запасом на ночной даунтайм/обслуживание сервера. Не 1
        # секунда (дефолт APScheduler, из-за которой джобы тихо терялись при
        # малейшей занятости event loop — см. _log_job_missed) и не 1 час
        # (первая правка — мало, если сервер уйдёт в простой на всю ночь).
        job_defaults={"misfire_grace_time": 6 * 3600},
    )
    scheduler.add_listener(_log_job_error, EVENT_JOB_ERROR)
    scheduler.add_listener(_log_job_missed, EVENT_JOB_MISSED)
    scheduler.add_job(check_deadlines, "interval", minutes=1, args=[app], id="deadline_checker")
    scheduler.add_job(check_reminders, "interval", minutes=5, args=[app], id="reminder_checker")
    scheduler.add_job(send_daily_checkin, "cron", hour=9, minute=0, args=[app], id="daily_checkin")
    scheduler.add_job(send_weekly_report, "cron", day_of_week="mon", hour=10, minute=0, args=[app], id="weekly_report")
    scheduler.add_job(send_inactive_reminder, "cron", hour=18, minute=0, args=[app], id="inactive_reminder")
    scheduler.add_job(check_premium_expiry, "cron", hour=10, minute=30, args=[app], id="premium_expiry_checker")
    scheduler.add_job(
        send_commitment_checkins, "cron",
        hour=balance.COMMITMENT_CHECKIN_HOUR, minute=balance.COMMITMENT_CHECKIN_MINUTE,
        args=[app], id="commitment_checkins",
    )
    scheduler.add_job(commitment_midnight_sweep, "cron", hour=0, minute=0, args=[app], id="commitment_midnight_sweep")
    scheduler.add_job(announce_release, args=[app], id="release_announce")  # разово при старте
    scheduler.start()
    logger.info("Планировщик запущен.")
    return scheduler
