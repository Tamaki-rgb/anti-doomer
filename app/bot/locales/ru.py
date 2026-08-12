"""
Текст интерфейса. Баланс игры (пороги XP/репутации/наград) — в
app/domain/balance.py, здесь только локализованные названия и строки.
"""
from app.bot.locales import common

DIFFICULTY_LABELS = {'easy': '🟢 Легко', 'medium': '🟡 Средне', 'hard': '🔴 Сложно'}

LEVEL_NAMES = {
    1: 'Новобранец', 2: 'Авантюрист', 3: 'Следопыт', 4: 'Охотник', 5: 'Легенда',
    6: 'Ветеран', 7: 'Мастер Дисциплины', 8: 'Герой Порядка', 9: 'Странник Воли',
    10: 'Рыцарь Продуктивности', 11: 'Хранитель Времени', 12: 'Стратег', 13: 'Полководец',
    14: 'Архонт Воли', 15: 'Титан Дисциплины', 16: 'Повелитель Привычек', 17: 'Верховный Страж',
    18: 'Несокрушимый', 19: 'Архимаг Фокуса', 20: 'Легендарный Герой', 21: 'Мифический Странник',
    22: 'Бессмертный', 23: 'Владыка Времени', 24: 'Аватар Дисциплины', 25: 'Вершитель Судьбы',
    26: 'Хранитель Вечности', 27: 'Демиург Порядка', 28: 'Абсолют Воли', 29: 'Существо Легенды',
    30: 'Повелитель Антидумера',
}
REPUTATION_TITLE_NAMES = [
    'Новобранец', 'Авантюрист', 'Следопыт', 'Охотник на Прокрастинацию', 'Легенда Гильдии',
    'Хранитель Чести', 'Столп Сообщества', 'Символ Доверия', 'Живая Легенда',
    'Икона Гильдии', 'Голос Народа',
]


def get_title(reputation: int) -> str:
    return common.get_title(REPUTATION_TITLE_NAMES, reputation)


def get_level_name(level: int) -> str:
    return common.get_level_name(LEVEL_NAMES, level)


CHOOSE_LANGUAGE = "🌍 Выбери язык / Choose language / Dil seçin:"
LANGUAGE_SET = "✅ Язык установлен: Русский"

# ──────────────────────────────────────────
# Регистрация
# ──────────────────────────────────────────

WELCOME_PRIVATE = """\
⚔️ *Приветствую, странник.*

Я — Гильдмейстер Анти-Думер.

Передо мной стоит задача: превратить твои цели в легенду, \
а прокрастинацию — в поверженного врага.

Начнём посвящение. Как тебя зовут, герой?
_(Придумай имя своего персонажа)_\
"""

FREE_TEXT_INVALID = "🚫 Такое имя не подходит (пусто или содержит только служебные символы). Попробуй ещё раз."
ASK_MOTIVATION = "📜 *Имя записано.*\n\nТеперь скажи — *почему* ты хочешь победить прокрастинацию?"
ASK_GOAL = "🔥 *Слова приняты.*\n\nНазови свою *главную цель.*\n\n_(Конкретно: «выпустить 100 Shorts»)_"

REGISTRATION_DONE = "✅ *Посвящение завершено!*\n\nДобро пожаловать, *{hero_name}*!\n\n🎯 Твоя цель: _{main_goal}_\n\nТеперь выбери свою гильдию."
NO_GUILDS_AVAILABLE = "😔 *Пока нет доступных гильдий.*\n\nПопроси кого-нибудь добавить бота в Telegram-группу."
GUILD_JOINED = "⚔️ *Ты вступил в гильдию «{guild_title}»!*\n\nТвой путь начался. Создай первый квест — нажми «📜 Новый квест»."
ALREADY_IN_GUILD = "⚔️ Ты уже состоишь в этой гильдии."

# ──────────────────────────────────────────
# Онбординг
# ──────────────────────────────────────────

ONBOARDING_STEP1 = """\
🎉 *Добро пожаловать в гильдию, {hero_name}!*

Вот как здесь всё устроено:

⚔️ *Шаг 1 из 3* — Создай свой первый квест
Нажми кнопку *«📜 Новый квест»* в меню ниже.

Квест — это любая реальная задача которую ты хочешь выполнить.\
"""

ONBOARDING_STEP2 = """\
📜 *Шаг 2 из 3* — Как работают квесты

Ты указываешь:
• Название задачи
• Сложность (Легко / Средне / Сложно)
• Дедлайн

Когда дедлайн наступит — бот напишет тебе в личку.
Ты отправляешь доказательство выполнения.
Гильдия голосует — и ты получаешь репутацию и XP.\
"""

ONBOARDING_STEP3 = """\
🏆 *Шаг 3 из 3* — Расти вместе с гильдией

📊 Репутация → открывает новые титулы
✨ XP → повышает уровень
🔥 Стрик → выполняй задачи каждый день

Лидерборд гильдии обновляется в реальном времени.

*Готов? Нажми «📜 Новый квест»!*\
"""

# ──────────────────────────────────────────
# Группа
# ──────────────────────────────────────────

GROUP_WELCOME_BOT = "⚔️ *Вас приветствует Гильдмейстер Анти-Думер.*\n\nОтныне эта группа — штаб гильдии авантюристов.\n\nВсе желающие вступить — перейдите ко мне в личные сообщения 👉 @{bot_username}"
GROUP_NEW_MEMBER = "⚔️ *Новый авантюрист прибыл в гильдию.*\n\n*{hero_name}* начинает своё путешествие.\n\n🎯 Главная цель: _{main_goal}_\n\nПожелаем ему удачи!"
GROUP_NEW_QUEST = "📜 *Новое испытание принято!*\n\n*{hero_name}* берётся за квест:\n*«{quest_title}»*\n\n⚔️ Сложность: {difficulty}\n💰 Награда: {points} репутации | {xp} XP\n⏳ Дедлайн: {deadline}"
GROUP_QUEST_PENDING_REVIEW = "📋 *Квест ожидает подтверждения гильдии!*\n\n*{hero_name}* заявляет о выполнении:\n*«{quest_title}»*\n\nУчастники гильдии, подтвердите результат:"
GROUP_QUEST_COMPLETED = "🏆 *Квест подтверждён гильдией!*\n\n*{hero_name}* выполнил испытание:\n*«{quest_title}»*\n\n✨ Репутация: +{points} | XP: +{xp}\n🔥 Стрик: {streak} дней\n📊 Уровень: {level} — _{level_name}_"
GROUP_QUEST_FAILED = "💔 *Испытание не покорилось...*\n\n*{hero_name}* не смог завершить:\n*«{quest_title}»*\n\nЭто не конец пути — это опыт. Гильдия поддерживает тебя! 💪"
GROUP_QUEST_REJECTED = "❌ *Квест отклонён гильдией.*\n\n*{hero_name}*, квест *«{quest_title}»* не прошёл проверку.\n\nНе сдавайся — попробуй снова!"
GROUP_DAILY_CHECKIN = "☀️ *Утренняя перекличка гильдии!*\n\nАвантюристы, какие подвиги планируете сегодня?\n\nОтветьте на это сообщение — и пусть гильдия знает о ваших планах!"
GROUP_WEEKLY_REPORT = "📊 *Еженедельный отчёт гильдии «{guild_title}»*\n\n🏆 Герой недели: *{hero_week}* ({points_week} очков)\n🔥 Лучший стрик: *{streak_hero}* ({streak} дней)\n⚔️ Самый активный: *{active_hero}* ({quests_count} квестов)\n📜 Всего выполнено квестов: {total_quests}\n\nПродолжайте в том же духе, авантюристы!"

# ──────────────────────────────────────────
# Квесты
# ──────────────────────────────────────────

ASK_QUEST_TITLE = "📜 *Новое испытание*\n\nКак называется твой квест?\n\nИли выбери шаблон:"
ASK_QUEST_DESC = "📝 Опиши квест подробнее — или нажми /skip чтобы пропустить."
ASK_QUEST_DIFFICULTY = "⚔️ Выбери сложность:"
ASK_QUEST_DEADLINE = "⏳ Когда дедлайн?"
ASK_QUEST_DEADLINE_CUSTOM = "Введи дату вручную:\n`ДД.ММ.ГГГГ ЧЧ:ММ`\n\nНапример: `25.12.2024 18:00`"

QUEST_TEMPLATES = [
    "📹 Записать видео",
    "📚 Прочитать книгу",
    "🏋️ Сходить в зал",
    "💻 Написать код",
    "📝 Написать статью",
    "🎯 Другое...",
]

QUEST_CREATED = "✅ *Квест принят!*\n\n*«{quest_title}»*\n⚔️ {difficulty} | 💰 +{points} репутации | ✨ +{xp} XP\n⏳ Дедлайн: {deadline}"
QUEST_DEADLINE_NOTIFICATION = "⏳ *Время испытания подошло к концу.*\n\nКвест: *«{quest_title}»*\n\nАвантюрист, доложите о результатах!"
QUEST_REMINDER_24H = "⏰ *Напоминание!*\n\nДо дедлайна квеста *«{quest_title}»* остался *1 день*.\n\nТы справишься! 💪"
QUEST_REMINDER_1H = "⚡ *Последний час!*\n\nКвест *«{quest_title}»* заканчивается через *1 час*.\n\nДавай, у тебя есть время! 🔥"
ASK_PROOF = "📸 Отлично! Отправь доказательство:\n— текстовый отчёт\n— фотографию (до 10 МБ)\n— видео (до 50 МБ)\n— документ/файл (до 20 МБ)"
QUEST_SENT_FOR_REVIEW = "📋 *Доказательство отправлено на проверку гильдии!*\n\nУчастники проголосуют за подтверждение квеста."
QUEST_COMPLETED_PRIVATE = "🏆 *Поздравляю, {hero_name}!*\n\nКвест *«{quest_title}»* подтверждён!\n\n✨ +{points} репутации | +{xp} XP\n🔥 Стрик: {streak} дней\n📊 Уровень: {level} — _{level_name}_"
QUEST_FAILED_PRIVATE = "💪 *Квест не покорился на этот раз.*\n\nЭто нормально — каждый провал делает тебя мудрее.\nГотов к следующему испытанию?"
QUEST_REJECTED_PRIVATE = "❌ *Квест отклонён гильдией.*\n\nНе сдавайся — попробуй снова!"

# Уведомления о наградах
REWARD_SINGLE_TITLE = "🎉 Новая награда!\n\n🏆 Титул:\n{title_name}{description_line}\n\nТеперь его можно выбрать командой\n/my_titles"
REWARD_SINGLE_CARD = "🎉 Новая награда!\n\n🛡 Новая карточка:\n{card_name}{description_line}\n\nТеперь её можно выбрать командой\n/my_cards"
REWARD_MULTIPLE = "🎉 Ты получил новые награды!\n\n{items}\n\nОткрыть инвентарь:\n/my_titles\n/my_cards"
INVALID_DATE_FORMAT = "❌ Неверный формат. Попробуй: `ДД.ММ.ГГГГ ЧЧ:ММ`"
DEADLINE_IN_PAST = "❌ Дедлайн не может быть в прошлом."
NO_ACTIVE_QUESTS = "📭 *У тебя нет активных квестов.*\n\nПервый квест — самый важный шаг.\n\nНажми «📜 Новый квест» и начни прямо сейчас!"

# ──────────────────────────────────────────
# Профиль
# ──────────────────────────────────────────

PROFILE_TEXT = """\
👤 *Профиль авантюриста*

🗡 Герой: *{hero_name}*
🎯 Цель: _{main_goal}_{extra_lines}

⭐ Уровень: {level} — _{level_name}_
✨ XP: {xp}
📊 Репутация: {reputation}
🎖 Статус: _{title}_

🔥 Стрик: {current_streak} дней (рекорд: {best_streak})

✅ Завершено: {quests_done}
❌ Провалено: {quests_failed}
📅 В гильдии с: {reg_date}

{achievements_line}\
"""

ACHIEVEMENTS_LINE = "🏅 *Достижения:* {achievements}"
NO_ACHIEVEMENTS = "🏅 *Достижений пока нет* — выполняй квесты!"

# ──────────────────────────────────────────
# Достижения
# ──────────────────────────────────────────

ACHIEVEMENT_UNLOCKED_PRIVATE = "🏅 *Новое достижение!*\n\n{icon} *{name}*\n_{description}_"
ACHIEVEMENT_UNLOCKED_GROUP = "🏅 *{hero_name}* получил достижение!\n\n{icon} *{name}*"

ACHIEVEMENTS_CATALOG = {
    "first_quest": {
        "icon": "⚔️",
        "name": "Первый шаг",
        "description": "Выполни свой первый квест",
    },
    "streak_3": {
        "icon": "🔥",
        "name": "Огненная серия",
        "description": "3 дня подряд выполнял квесты",
    },
    "streak_7": {
        "icon": "💫",
        "name": "Железная воля",
        "description": "7 дней подряд без пропусков",
    },
    "streak_30": {
        "icon": "👑",
        "name": "Легенда дисциплины",
        "description": "30 дней подряд — ты непобедим",
    },
    "quests_5": {
        "icon": "🗡️",
        "name": "Бывалый авантюрист",
        "description": "Завершил 5 квестов",
    },
    "quests_10": {
        "icon": "🛡️",
        "name": "Ветеран гильдии",
        "description": "Завершил 10 квестов",
    },
    "quests_25": {
        "icon": "🏆",
        "name": "Герой гильдии",
        "description": "Завершил 25 квестов",
    },
    "hard_quest": {
        "icon": "💎",
        "name": "Смельчак",
        "description": "Выполнил сложный квест",
    },
    "hard_quests_5": {
        "icon": "🐉",
        "name": "Убийца драконов",
        "description": "Выполнил 5 сложных квестов",
    },
    "reputation_100": {
        "icon": "⭐",
        "name": "Восходящая звезда",
        "description": "Набрал 100 очков репутации",
    },
}

# ──────────────────────────────────────────
# Лидерборд
# ──────────────────────────────────────────

LEADERBOARD_HEADER = "🏆 *Лидеры гильдии «{guild_title}»*\n\n"
LEADERBOARD_ROW = "{rank}. {medal} *{hero_name}* — {reputation} очков | Ур.{level} _{title}_\n"
LEADERBOARD_EMPTY = "😔 В гильдии пока нет участников."
MEDALS = {1: "🥇", 2: "🥈", 3: "🥉"}

# Меню лидерборда (кнопка внутри "Мои квесты" — см. app/bot/handlers/quest.py::my_quests)
LEADERBOARD_MENU_HEADER = "🏆 *Лидерборд*\n"
LEADERBOARD_MENU_BTN = "🏆 Лидерборд"
LEADERBOARD_YOUR_GUILD_RANK = "📍 Твоё место в гильдии «{guild_title}»: *#{rank}* из {total}\n"
LEADERBOARD_NOT_IN_GUILD = "📍 Ты пока не состоишь в гильдии.\n"
LEADERBOARD_XP_BTN = "🌍 Топ-10 по XP"
LEADERBOARD_REP_BTN = "🌍 Топ-10 по Репутации"
LEADERBOARD_BACK_BTN = "◀️ Назад"
GLOBAL_LEADERBOARD_XP_HEADER = "🌍 *Глобальный топ-10 — по XP*\n\n"
GLOBAL_LEADERBOARD_REP_HEADER = "🌍 *Глобальный топ-10 — по Репутации*\n\n"
GLOBAL_LEADERBOARD_XP_ROW = "{rank}. {medal} *{hero_name}* ({guild_name}) — {xp} XP | Ур.{level}\n"
GLOBAL_LEADERBOARD_REP_ROW = "{rank}. {medal} *{hero_name}* ({guild_name}) — {reputation} репутации | _{title}_\n"
GLOBAL_LEADERBOARD_NO_GUILD = "без гильдии"

# ──────────────────────────────────────────
# История гильдии
# ──────────────────────────────────────────

HISTORY_HEADER = "📖 *История гильдии «{guild_title}»*\n\n"
HISTORY_EMPTY = "📭 В гильдии пока нет событий."
HISTORY_EVENT_TEMPLATES = {
    "new_member":      "⚔️ *{hero_name}* вступил в гильдию",
    "new_quest":       "📜 *{hero_name}* взял квест «{quest_title}»",
    "quest_completed": "🏆 *{hero_name}* завершил «{quest_title}»",
    "quest_failed":    "💔 *{hero_name}* не покорил «{quest_title}»",
    "quest_pending":   "📋 *{hero_name}* отправил квест «{quest_title}» на проверку",
    "quest_rejected":  "❌ Квест *{hero_name}* «{quest_title}» отклонён",
    "role_changed":    "🛡 Роль *{hero_name}* изменена",
    "team_quest":      "⚔️ Командный квест «{quest_title}» начат",
    "achievement":     "🏅 *{hero_name}* получил достижение",
    "commitment_done":   "📿 *{hero_name}* выполнил обязательство «{quest_title}»",
    "commitment_missed": "📿 *{hero_name}* пропустил обязательство «{quest_title}»",
}

# ──────────────────────────────────────────
# Гильдия
# ──────────────────────────────────────────

ROLE_OWNER = "👑 Владелец"
ROLE_ADMIN = "🛡 Администратор"
ROLE_MEMBER = "⚔️ Участник"
ROLE_LABELS = {"OWNER": ROLE_OWNER, "ADMIN": ROLE_ADMIN, "MEMBER": ROLE_MEMBER}
GUILD_REGISTERED = "⚔️ Гильдия *{title}* зарегистрирована! Вы — первый владелец."
GUILD_ALREADY_EXISTS = "⚔️ Гильдия *{title}* уже зарегистрирована!"
SELECT_ACTIVE_GUILD = "⚔️ Выбери активную гильдию:"
ACTIVE_GUILD_SET = "✅ Активная гильдия: *{title}*"

# ──────────────────────────────────────────
# Голосование
# ──────────────────────────────────────────

VOTE_CONFIRM = "✅ Подтвердить"
VOTE_REJECT = "❌ Отклонить"
VOTE_OWN_QUEST = "⚠️ Нельзя голосовать за свой квест."
VOTE_ALREADY = "⚠️ Ты уже проголосовал."
VOTE_REGISTERED = "✅ Голос принят!"

# ──────────────────────────────────────────
# Донат
# ──────────────────────────────────────────

DONATE_MENU = """\
💎 *Поддержать Anti-Doomer*

*👤 Personal Premium* — {personal_price}⭐ / {personal_days} дней:
▸ Кастомный emoji рядом с именем в профиле и лидерборде
▸ Личная заметка (девиз) в профиле
▸ Эксклюзивная карточка «Premium» в коллекции

*🏰 Guild Premium* — {guild_price}⭐ / {guild_days} дней (на всю гильдию):
▸ Кастомные GIF гильдии для успеха/провала/поддержки/юбилейных побед — свои, а не общие
▸ Бейдж 🏰 в лидерборде и в карточке гильдии

*☕ Просто поддержать* — любая сумма, без привилегий, чисто от души.

Выбери способ поддержки:\
"""

DONATE_THANKS = """\
🙏 *Огромное спасибо, {hero_name}!*

Ты поддержал Anti-Doomer.
Гильдия не забудет этого подвига!\
"""

# ──────────────────────────────────────────
# Help
# ──────────────────────────────────────────

HELP_TEXT = """\
📖 *Справочник авантюриста*

*Основные команды:*
/start — регистрация и главное меню
/help — эта справка
/cancel — отменить текущее действие

*Меню:*
🗡 *Мои квесты* — активные квесты + создание нового
📿 *Обязанности* — ежедневные обязательства (не квесты — образ жизни)
🏰 *Гильдия* — рейтинг, история, смена гильдии
👤 *Профиль* — статистика, настройки, питомцы/снаряжение
💎 *Поддержать* — донат и премиум

*Как работают квесты:*
1. Создай квест с дедлайном
2. Выполни задачу до дедлайна
3. Отправь доказательство
4. Гильдия голосует и подтверждает
5. Получи репутацию и XP

*Сложность квестов:*
🟢 Легко = +10 репутации, +15 XP
🟡 Средне = +20 репутации, +35 XP
🔴 Сложно = +40 репутации, +70 XP

*Вопросы?* Пиши @AntiDoomerSupport\
"""

# ──────────────────────────────────────────
# Общие
# ──────────────────────────────────────────

REACTION_FIRE = "🔥 Поддержать"
REACTION_MUSCLE = "💪 Мотивировать"
REACTION_LAUGH = "😂 Подшутить"
NOT_REGISTERED = "👋 Ты ещё не зарегистрирован.\n\nНапиши /start"
NOT_IN_GUILD = "🏰 Ты пока не состоишь ни в одной гильдии.\n\nЧтобы начать играть:\n1. Добавь бота в группу.\n2. Напиши в группе команду /join.\n3. Вернись сюда."
JOIN_GUILD_INSTRUCTIONS = "🏰 Ты пока не состоишь ни в одной гильдии.\n\nЧтобы начать играть:\n1. Добавь бота в группу.\n2. Напиши в группе команду /join.\n3. Вернись сюда."
JOIN_GUILD_BUTTON = "🏰 Вступить в гильдию"
OPEN_PROFILE_BUTTON = "👤 Открыть профиль"
WELCOME_TO_GUILD_MESSAGE = "🎉 Добро пожаловать в гильдию!\n\nТеперь ты можешь:\n• создавать квесты;\n• выполнять задания;\n• получать достижения;\n• участвовать в жизни гильдии."
ERROR_GENERIC = "⚠️ Что-то пошло не так. Попробуй ещё раз."

# ──────────────────────────────────────────
# Донат V3 (дополнение)
# ──────────────────────────────────────────

DONATE_PERSONAL_PREMIUM_INFO = """\
👑 *Личный Премиум*

Что получаешь на {days} дней:
— Значок 👑 рядом с именем в лидерборде
— Уникальный титул «Покровитель»
— Приоритетная строка в истории гильдии
— Наша вечная благодарность

По истечении срока Premium можно продлить повторной покупкой.

Стоимость: *{price} ⭐ Telegram Stars*\
"""

DONATE_GUILD_PREMIUM_INFO = """\
🏰 *Гильдейский Премиум*

Что получает *вся гильдия* на {days} дней:
— Кастомные GIF-паки вместо стандартных
— Загрузка своих гифок через /upload_gif
— Расширенная статистика гильдии
— Значок 🏰 в названии гильдии в отчётах
— Объявление о Премиуме в группу

Стоимость: *{price} ⭐ Telegram Stars*
_(Только для владельца гильдии)_\
"""

DONATE_COFFEE_INFO = """\
☕ *Купить авторам кофе*

Мы создаём Anti-Doomer в свободное время.
Твоя поддержка помогает двигаться вперёд!

Выбери сумму:\
"""

PERSONAL_PREMIUM_ACTIVATED = """\
👑 *Личный Премиум активирован!*

Ты теперь *Покровитель гильдии* до *{until}*.
Значок 👑 появится рядом с твоим именем.

Настрой свой профиль:
`/set_emoji` — свой значок вместо 👑
`/set_note текст` — личная заметка в профиле\
"""

PERSONAL_PREMIUM_EXPIRING_SOON = """\
⏳ *Твой личный Premium скоро закончится!*

Действует до *{until}*.
Продли его в меню «💎 Поддержать», чтобы не потерять кастомный emoji, заметку и значок.\
"""

PERSONAL_PREMIUM_EXPIRING_IN_DAYS = """\
⏳ *Твой личный Premium закончится через {days} дн.!*

Действует до *{until}*.
Продли его в меню «💎 Поддержать», чтобы не потерять кастомный emoji, заметку и значок.\
"""

PERSONAL_PREMIUM_EXPIRED = """\
👑 *Твой личный Premium истёк.*

Кастомный emoji и заметка временно скрыты.
Продли Premium в меню «💎 Поддержать», чтобы вернуть их.\
"""

GUILD_PREMIUM_EXPIRING_IN_DAYS = """\
⏳ *Premium гильдии «{guild_title}» закончится через {days} дн.!*

Действует до *{until}*.
Продлите в меню «💎 Поддержать», чтобы не потерять доступ к своим GIF.\
"""

GUILD_PREMIUM_EXPIRED = """\
🏰 *Premium гильдии «{guild_title}» истёк.*

Доступ к своим кастомным GIF временно скрыт (используются общие). Продлите
Premium в меню «💎 Поддержать» — все ваши GIF вернутся автоматически.\
"""

GUILD_PREMIUM_ACTIVATED = """\
🏰 *Гильдейский Премиум активирован!*

Гильдия *«{guild_title}»* получила Премиум до *{until}*.

Теперь ты можешь загружать кастомные GIF:
Отправь GIF боту с командой /upload_gif success или /upload_gif fail\
"""

GUILD_PREMIUM_ANNOUNCED = """\
🏰 *Гильдия получила Премиум-статус!*

*{hero_name}* поддержал гильдию *«{guild_title}»*.

Премиум активен до *{until}*.
Теперь нас ждут кастомные GIF и расширенная статистика! 🎉\
"""

# ──────────────────────────────────────────
# Состав гильдии
# ──────────────────────────────────────────

GUILD_MEMBERS_HEADER = "⚔️ *Состав гильдии «{guild_title}»*\n\n"
GUILD_MEMBERS_EMPTY  = "😔 В гильдии пока нет участников."

GUILD_MEMBER_ROW = "{role_icon} *{hero_name}* — {title} | {reputation} очков\n"

ROLE_ICONS = {
    "OWNER":  "👑",
    "ADMIN":  "🛡",
    "MEMBER": "⚔️",
}

# ── Лимиты доказательств квеста ───────────────────────────────
PROOF_TOO_LARGE = "❌ Файл слишком большой (лимит: {limit_mb} МБ для {kind}).\n\nОтправь файл меньшего размера или текстовый отчёт."
PROOF_KIND_PHOTO = "фото"
PROOF_KIND_VIDEO = "видео"
PROOF_KIND_DOCUMENT = "документов"

# ── Кнопки главного меню (Reply-клавиатура) ─────────────────────
MENU_NEW_QUEST     = "📜 Новый квест"
MENU_MY_QUESTS     = "🗡 Мои квесты"
MENU_LEADERBOARD   = "🏆 Лидеры"
MENU_HISTORY       = "📖 История гильдии"
MENU_PROFILE       = "👤 Профиль"
MENU_STATS         = "📈 Статистика"
MENU_SUPPORT       = "💎 Поддержать"
MENU_HELP          = "❓ Помощь"
MENU_LEADERBOARD   = "🏆 Лидерборд"
MENU_SWITCH_GUILD  = "⚔️ Сменить гильдию"
MENU_SETTINGS      = "⚙️ Настройки"
MENU_GUILD         = "🏰 Гильдия"
PROFILE_SETTINGS_BTN = "⚙️ Настройки"
PROFILE_STATS_BTN = "📈 Статистика"
PROFILE_PETS_BTN = "🐾 Питомцы и снаряжение"
PROFILE_REFERRALS_BTN = "👥 Рефералы"
REFERRAL_INFO_HEADER = "👥 *Твои рефералы*\n\nТвоя ссылка: {link}\n\nПодтверждено: *{confirmed}* из {total} приглашённых\n_(подтверждён = выполнил хотя бы 1 квест)_\n"
REFERRAL_CONFIRMED_MARK = "✅"
REFERRAL_PENDING_MARK = "⏳"
REFERRAL_ROW = "{status} {hero_name}\n"
PETS_COMING_SOON = "🐾 *Питомцы и снаряжение*\n\nЭтот раздел скоро появится. Фундамент уже заложен — осталось наполнить содержанием."
GUILD_HISTORY_BTN = "📖 История"
GUILD_SWITCH_BTN = "🔄 Сменить гильдию"

# ── Регистрация: доп. сообщения ─────────────────────────────────
ALREADY_REGISTERED   = "⚔️ Ты уже зарегистрирован, *{hero_name}*!\n\nИспользуй меню ниже."
REGISTRATION_ERROR   = "⚠️ Ошибка при регистрации. Попробуй /start снова.\n\n_{error}_"
JOIN_GUILD_ERROR     = "⚠️ Ошибка при вступлении. Попробуй /start снова.\n\n_{error}_"
REGISTRATION_CANCELLED = "Регистрация отменена. Напиши /start"

# ── Настройки ─────────────────────────────────────────────────
SETTINGS_BTN_NAME     = "✏️ Изменить имя героя"
SETTINGS_BTN_GOAL      = "🎯 Изменить главную цель"
SETTINGS_BTN_LANG      = "🌍 Изменить язык"
SETTINGS_BTN_CLOSE     = "❌ Закрыть"
SETTINGS_MENU_TEXT     = "⚙️ *Настройки*\n\n🗡 Герой: *{hero_name}*\n🎯 Цель: _{main_goal}_\n🌍 Язык: {lang_label}\n\nЧто хочешь изменить?"
SETTINGS_CLOSED        = "✅ Настройки закрыты."
SETTINGS_ASK_NAME      = "✏️ *Введи новое имя героя:*\n_(или /cancel)_"
SETTINGS_ASK_GOAL      = "🎯 *Введи новую главную цель:*\n_(или /cancel)_"
SETTINGS_ASK_LANG      = "🌍 *Выбери язык:*"
SETTINGS_BACK          = "← Назад"
SETTINGS_NAME_TOO_LONG = "❌ Максимум 100 символов."
SETTINGS_GOAL_TOO_LONG = "❌ Максимум 500 символов."
SETTINGS_NAME_CHANGED  = "✅ Имя изменено:\n*{old_name}* → *{new_name}*"
SETTINGS_GOAL_CHANGED  = "✅ Цель обновлена:\n🎯 _{new_goal}_"
SETTINGS_LANG_CHANGED  = "✅ Язык изменён: {lang_label}"
SETTINGS_CANCELLED     = "❌ Изменения отменены."

PROFILE_ROLE_WORD = "Роль"
PROFILE_TITLE_WORD = "Титул"
PROFILE_PATRON_LABEL = "Покровитель Авантюристов"

# ── Статистика ────────────────────────────────────────────────
STATS_TEXT = "📈 *Моя статистика*\n\n🗡 Герой: *{hero_name}*\n📅 В гильдии с: {reg_date}\n\n⭐ Уровень: {level} — _{level_name}_\n{xp_line}\n📊 Репутация: {reputation}{next_title_line}\n\n🔥 Текущий стрик: {current_streak} дней\n🏆 Рекордный стрик: {best_streak} дней\n\n✅ Выполнено квестов: {quests_done}\n❌ Провалено: {quests_failed}\n📈 Процент успеха: *{rate}%*"
STATS_XP_LEFT      = "✨ XP: {xp} (до {next_level} ур.: ещё {xp_left} XP)"
STATS_XP_MAX       = "✨ XP: {xp} (максимальный уровень!)"
STATS_NEXT_TITLE   = "\n🎖 До «{title}»: ещё {rep_left} очков"

# ── История / состав гильдии ────────────────────────────────────
HISTORY_HEADER       = "📖 *История гильдии «{guild_title}»*\n\n"
HISTORY_MEMBERS_WORD = "👥 *Состав:*\n"
HISTORY_OWNER_LINE   = "  👑 {owner_name} — {owner_label}\n"
HISTORY_ADMIN_LINE   = "  🛡 {admin_name} — {admin_label}\n"
HISTORY_MEMBER_COUNT = "  ⚔️ Участников: {count}\n\n"
LABEL_OWNER          = "Владелец"
LABEL_ADMIN          = "Администратор"
NO_OWNER_PLACEHOLDER = "—"
MEMBERS_HEADER       = "⚔️ *Состав гильдии «{guild_title}»*\n\n"

# ── guild_manage.py: управление гильдией ────────────────────────
GM_STATS_FORBIDDEN = "🛡 Только владелец и администраторы могут смотреть статистику."
GM_ONLY_OWNER_PROMOTE = "👑 Только владелец может назначать администраторов."
GM_ONLY_OWNER_ROLES = "👑 Только владелец может изменять роли."
GM_PROMOTE_USAGE = "Использование: `/promote Имя_героя`"
GM_DEMOTE_USAGE = "Использование: `/demote Имя_героя`"
GM_HERO_NOT_FOUND_IN_GUILD = "❌ Герой *{hero_name}* не найден в гильдии."
GM_HERO_NOT_FOUND = "❌ Герой *{hero_name}* не найден."
GM_CANNOT_CHANGE_OWNER = "❌ Нельзя изменить роль владельца."
GM_CANNOT_DEMOTE = "❌ Можно понизить только Администратора."
GM_PROMOTED = "🛡 *{hero_name}* теперь Администратор гильдии!"
GM_DEMOTED = "⚔️ *{hero_name}* теперь Участник гильдии."
GM_GUILD_INFO_TEXT = "🏰 *Гильдия «{guild_title}»*{premium_line}\n\n👑 Владелец: *{owner_name}*\n👥 Участников: *{member_count}*\n📜 Всего выполнено квестов: *{total_quests}*\n📅 Основана: {created_at}\n\n🏆 *Топ-3:*\n{top3_text}"
GM_GUILD_PREMIUM_LINE = "\n🏰 *Premium* до {until}"
GM_TOP3_ROW = "  {medal} {hero_name} — {reputation} очков\n"
GM_TOP3_EMPTY = "  Пока нет данных"
GM_STATS_TEXT = "📊 *Статистика гильдии «{guild_title}»*\n_(за последние 7 дней)_\n\n👥 Участников: *{member_count}*\n✅ Выполнено квестов: *{completed_week}*\n❌ Провалено квестов: *{failed_week}*\n🔥 Средний стрик: *{avg_streak} дней*\n\n😴 *Неактивны 3+ дней:*\n{inactive_names}"
GM_ALL_ACTIVE = "Все активны 🎉"
GM_UPLOAD_PREMIUM_REQUIRED = "🏰 *Кастомные GIF доступны только с Гильдейским Premium.*\n\nНажми «{support_btn}» чтобы узнать подробнее."
GM_UPLOAD_USAGE = "Использование:\n`/upload_gif success` — победные GIF\n`/upload_gif fail` — провальные GIF\n`/upload_gif support` — GIF поддержки\n`/upload_gif celebration` — юбилейные GIF (каждые 5 побед подряд)"
GM_UPLOAD_TYPE_SUCCESS = "🏆 победные"
GM_UPLOAD_TYPE_FAIL = "💔 провальные"
GM_UPLOAD_TYPE_SUPPORT = "💪 поддержки"
GM_UPLOAD_TYPE_CELEBRATION = "🎉 юбилейных побед (каждые 5 побед подряд)"
GM_UPLOAD_PROMPT = "📤 *Загрузка {label} GIF*\n\nСейчас загружено: *{count}/{max}*\n\nОтправь любую анимацию Telegram — я покажу превью и спрошу подтверждение.\nИли напиши /cancel чтобы отменить."
GM_UPLOAD_NOT_ANIMATION = "❌ Это не анимация Telegram. Отправь GIF, встроенную анимацию или короткий mp4-анимацию."
GM_UPLOAD_CONFIRM_CAPTION = "📎 *{file_name}*\n\nДобавить эту GIF в медиатеку гильдии?"
GM_UPLOAD_BTN_ADD = "✅ Добавить в медиатеку"
GM_UPLOAD_BTN_CANCEL = "❌ Отмена"
GM_UPLOAD_CANCELLED = "❌ Загрузка отменена."
GM_UPLOAD_LIMIT_REACHED = "❌ Лимит достигнут — максимум {max} GIF на каждый тип."
GM_UPLOAD_ADDED = "✅ *{file_name}* добавлена в медиатеку гильдии!"
GM_MYGIFS_FORBIDDEN = "🛡 Медиатека доступна только владельцу и администраторам."
GM_MYGIFS_PREMIUM_REQUIRED = "🏰 Медиатека доступна только с Гильдейским Premium."
GM_MYGIFS_HEADER = "🎬 *Медиатека гильдии «{guild_title}»*\n\n"
GM_MYGIFS_DELETE_HINT = "\nДля удаления: `/delete_gif <id>`"
GM_DELETE_FORBIDDEN = "🛡 Удалять GIF могут только владелец и администраторы."
GM_DELETE_USAGE = "Использование: `/delete_gif <id>`\n\nID смотри в `/my_gifs`"
GM_DELETE_DONE = "✅ GIF удалена."
GM_DELETE_NOT_FOUND = "❌ GIF не найдена. Проверь ID через `/my_gifs`"

# ── guild.py: регистрация/вступление в группе ────────────────────
GUILD_CMD_GROUP_ONLY = "Эту команду нужно написать в группе."
JOIN_CMD_GROUP_ONLY = "Эту команду нужно написать в группе-гильдии."
GUILD_NOT_REGISTERED_YET = "⚔️ Эта группа ещё не зарегистрирована.\nНапиши /register_guild"
JOIN_NEED_PRIVATE_REGISTER = "⚔️ Сначала зарегистрируйся у бота в личке!\nОткрой @{bot_username} и напиши /start"
JOIN_ALREADY_MEMBER = "⚔️ *{hero_name}*, ты уже в гильдии «{guild_title}»!\nАктивная гильдия обновлена ✅"
JOIN_SUCCESS_GROUP = "⚔️ *{hero_name}* вступил в гильдию «{guild_title}»! ✅"

# ── inventory.py: титулы/карточки/emoji/заметка ──────────────────
INV_NOT_REGISTERED_SHORT = "Напиши /start для регистрации."
INV_TITLES_EMPTY = "🎖 *Твоя коллекция титулов пуста.*\n\nТитулы выдаются за участие в ивентах и конкурсах гильдии."
INV_MY_TITLES_HEADER = "🎖 *Твои титулы:*\n\n"
INV_SELECT_BTN = "Выбрать «{name}»"
INV_TITLE_SET = "✅ Активный титул: *«{name}»*"
INV_TITLE_NOT_FOUND = "❌ Титул не найден."
INV_CARDS_EMPTY = "🎴 *Твоя коллекция карточек пуста.*\n\nКарточки выдаются за участие в ивентах гильдии."
INV_MY_CARDS_HEADER = "🎴 *Твои карточки:*\n\n"
INV_CARD_SET = "✅ Активная карточка: *«{name}»*"
INV_CARD_NOT_FOUND = "❌ Карточка не найдена."
INV_EMOJI_PREMIUM_REQUIRED = "👑 Кастомный emoji доступен только с *Личным Premium*.\n\nНажми «{support_btn}» чтобы узнать подробнее."
INV_EMOJI_PROMPT = "⚔️ *Выбери свой кастомный emoji:*\n\nОн будет отображаться рядом с твоим именем в профиле и лидерборде."
INV_EMOJI_INVALID = "❌ Недопустимый emoji."
INV_EMOJI_SET = "✅ Твой кастомный emoji: *{emoji}*"
INV_NOTE_PREMIUM_REQUIRED = "👑 Личная заметка доступна только с *Личным Premium*."
INV_NOTE_EMPTY_ERROR = "❌ Заметка не может быть пустой.\nНапиши что-нибудь после команды, например:\n`/set_note Твой девиз здесь`"
INV_NOTE_SAVED = "✅ Личная заметка сохранена:\n_{note}_"
INV_NOTE_TRUNCATED = "✂️ Заметка была длиннее 60 символов — обрезал до допустимой длины."
INV_NOTE_PROMPT = "📝 Напиши заметку после команды:\n`/set_note Твой девиз здесь` (до 60 символов)"

# ── donate.py: остальные строки ───────────────────────────────
DONATE_PERSONAL_ACTIVE_UNTIL = "👑 Личный Premium — активен до {until} ✅"
DONATE_PERSONAL_ACTIVE = "👑 Личный Premium — активен ✅"
DONATE_PERSONAL_BTN = "👑 Личный Premium — {price} ⭐ / {days} дней"
DONATE_PERSONAL_EXTEND_BTN = "👑 Продлить личный Premium (+{days} дней) — {price} ⭐"
DONATE_GUILD_EXTEND_BTN = "🏰 Продлить Premium гильдии (+{days} дней) — {price} ⭐"
DONATE_GUILD_ACTIVE_UNTIL_BTN = "✅ Гильдейский Premium активен до {until}"
DONATE_GUILD_BTN = "🏰 Гильдейский Premium — {price} ⭐ / {days} дней"
DONATE_COFFEE_BTN = "☕ Купить авторам кофе"
DONATE_PAY_STARS_BTN = "⭐ Оплатить {price} Stars"
DONATE_BACK_BTN = "← Назад"
DONATE_PERSONAL_ACTIVE_ALERT = "👑 Твой личный Premium активен до {until}!"
DONATE_PERSONAL_ACTIVE_ALERT_NO_DATE = "👑 Твой личный Premium уже активен!"
DONATE_GUILD_ACTIVE_ALERT = "🏰 Гильдейский Premium активен до {until}"
DONATE_GUILD_OWNER_ONLY = "🏰 Купить Guild Premium может только владелец гильдии."
DONATE_COFFEE_15 = "☕ 15 ⭐"
DONATE_COFFEE_30 = "☕ 30 ⭐"
DONATE_COFFEE_50 = "☕ 50 ⭐"
DONATE_INVOICE_PERSONAL_TITLE = "👑 Личный Premium — Anti-Doomer"
DONATE_INVOICE_PERSONAL_DESC = "Покровитель Авантюристов на {days} дней: emoji, заметка, значок"
DONATE_INVOICE_PERSONAL_LABEL = "Личный Premium"
DONATE_INVOICE_GUILD_TITLE = "🏰 Гильдейский Premium — Anti-Doomer"
DONATE_INVOICE_GUILD_DESC = "Кастомные GIF и плюшки для всей гильдии на {days} дней"
DONATE_INVOICE_GUILD_LABEL = "Гильдейский Premium"
DONATE_INVOICE_COFFEE_TITLE = "☕ Кофе для авторов — Anti-Doomer"
DONATE_INVOICE_COFFEE_DESC = "Поддержка авторов проекта"
DONATE_INVOICE_COFFEE_LABEL = "Кофе"
DONATE_CARD_ADDED_CAPTION = "🎴 *Карточка «{card_name}» добавлена в твою коллекцию!*\n\nВыбери её активной: /my_cards"

# ── quest.py: оставшиеся строки ───────────────────────────────
BTN_CANCEL = "❌ Отменить"
DEADLINE_IN_HOURS_0 = "через 0 ч."
DEADLINE_IN_HOURS = "через {hours} ч."
DEADLINE_IN_DAYS = "через {days} д."
QUEST_CREATION_CANCELLED = "❌ Создание квеста отменено."
ACTION_CANCELLED = "❌ Действие отменено."
ASK_QUEST_TITLE_PLAIN = "📜 Введи название квеста:"
DIFF_EASY_BTN = "🟢 Легко (+10)"
DIFF_MEDIUM_BTN = "🟡 Средне (+20)"
DIFF_HARD_BTN = "🔴 Сложно (+40)"
DL_1H_BTN = "⏰ 1 час"
DL_3H_BTN = "⏰ 3 часа"
DL_6H_BTN = "⏰ 6 часов"
DL_1D_BTN = "📅 1 день"
DL_2D_BTN = "📅 2 дня"
DL_3D_BTN = "📅 3 дня"
DL_7D_BTN = "📅 1 неделя"
DL_14D_BTN = "📅 2 недели"
DL_CUSTOM_BTN = "✏️ Своё"
ASK_CUSTOM_DEADLINE = "✏️ Введи срок:\n\n• Часы: `12ч` или `12h`\n• Дни: `3д` или `3d`\n• Недели: `2н` или `2w`"
DEADLINE_PARSE_ERROR = "❌ Не понял. Попробуй:\n`3д` — 3 дня\n`12ч` — 12 часов\n`2н` — 2 недели"
DEADLINE_TOO_LONG = "❌ Максимальный срок — 1 год."
CREATE_QUEST_BTN = "📜 Создать квест"
MY_QUESTS_HEADER = "🗡 *Твои активные квесты:*\n\n"
TIME_LEFT_HOURS = "осталось {hours}ч"
TIME_LEFT_DAYS = "осталось {days}д"
TIME_OVERDUE = "просрочен"
QUEST_REP_XP_LINE = "+{points} реп | +{xp} XP | {time_left}\n\n"
FINISH_EARLY_BTN = "✅ Завершить «{title}»"
SUPPORT_BTN = "💪 Поддержать"
NEED_VOTES_LINE = "\n\n_Нужно голосов: {votes_needed}_"
PROOF_FROM = "Доказательство от {hero_name}"
STREAK_CELEBRATION = "🎉 *{streak} побед подряд!*"
TITLE_GRANTED_GROUP = "🎖 *{hero_name}* получил титул «{title_name}»!"
REFERRAL_TITLE_GRANTED_MSG = "🎉 Твой реферал выполнил первый квест! Ты получил титул: *{title_name}*"
GM_TOP3_CARD_CAPTION = "🎴 *Карточка «{card_name}»* за топ-3 гильдии!"
SUPPORT_ALREADY_SENT = "💪 Поддержка уже была отправлена!"
SUPPORT_SENT = "💪 Ты поддержал товарища!"
SUPPORTED_BY_BTN = "💪 {voter_name} поддержал!"
MEMBER_FALLBACK = "Участник"

HISTORY_EVENT_FALLBACK = "▸ Событие"

# ── Ежедневные обязательства (Daily Commitments) ─────────────
# Отдельная от квестов система — см. PROGRESS.md, философия АнтиДумера.

MENU_COMMITMENTS = "📿 Обязанности"

COMMIT_MENU_HEADER = "📿 *Твои ежедневные обязательства*\n\n"
COMMIT_LIST_ITEM = "▸ *{title}* — 🔥 {streak} дней\n"
COMMIT_EMPTY = "📭 У тебя пока нет ни одного ежедневного обязательства.\n\nЭто не квест и не задача с дедлайном — это то, что формирует твой образ жизни день за днём."
COMMIT_LIMIT_REACHED = "⚠️ Максимум {limit} активных обязательства одновременно.\n\nЭто намеренное ограничение — распыляться на десяток привычек сразу не работает. Удали одно, если хочешь добавить другое."
COMMIT_ADD_BTN = "➕ Добавить обязательство"
COMMIT_ADD_ASK_TITLE = "📿 Как называется твоё обязательство?\n\nНапример: _Изучать английский_, _Тренироваться_, _Читать книгу_."
COMMIT_ADD_ASK_DESC = "Хочешь добавить короткое описание? Напиши его, или отправь /skip, чтобы пропустить."
COMMIT_ADD_TITLE_TOO_LONG = "⚠️ Название слишком длинное (максимум 100 символов). Попробуй короче."
COMMIT_ADD_DESC_TOO_LONG = "⚠️ Описание слишком длинное (максимум 300 символов). Попробуй короче."
COMMIT_CREATED = "✅ Обязательство *«{title}»* добавлено.\n\nКаждый день в 19:00 бот будет спрашивать, выполнил ли ты его. Никто не заставлял тебя выбрать этот путь — но раз выбрал, будь честен с собой."
COMMIT_DELETE_BTN = "🗑 Удалить"
COMMIT_DELETE_CONFIRM = "Удалить обязательство *«{title}»*?\n\nИстория и статистика сохранятся, но бот больше не будет спрашивать о нём каждый день."
COMMIT_DELETE_YES_BTN = "🗑 Да, удалить"
COMMIT_DELETE_NO_BTN = "Отмена"
COMMIT_DELETED = "🗑 Обязательство *«{title}»* удалено."
COMMIT_STATS_BTN = "📊 Статистика"
COMMIT_STATS_TEXT = (
    "📊 *Статистика: «{title}»*\n\n"
    "🔥 Текущий стрик: *{current_streak}* дней\n"
    "🏆 Лучший стрик: *{best_streak}* дней\n"
    "✅ Выполнено всего: *{times_completed}* раз\n"
    "📈 Процент выполнения: *{percentage}%*\n"
    "_(с момента создания — {days_since_created} дней назад)_"
)
COMMIT_BACK_BTN = "◀ Назад"
COMMIT_DETAILS_HEADER = "📿 *«{title}»*{description_line}\n\n🔥 Стрик: *{streak}* дней\n"

# ── Чек-ин ────────────────────────────────────────────────────

COMMIT_CHECKIN_QUESTION = "⏰ Пришло время выполнить своё ежедневное обязательство.\n\nСегодня ты занимался: *{title}*?"
COMMIT_CHECKIN_YES_BTN = "✅ Да"
COMMIT_CHECKIN_NO_BTN = "❌ Нет"
COMMIT_CHECKIN_SNOOZE_BTN = "⏳ Напомнить позже"
COMMIT_SNOOZED_MSG = "⏳ Хорошо, напомню через час."
COMMIT_CHECKIN_STALE_BTN = "⌛ Эта кнопка уже устарела — открой обязательства заново через меню."
COMMIT_SNOOZE_REMINDER_QUESTION = "⏰ Как и обещал — напоминаю.\n\nТы занимался: *{title}*?"

COMMIT_CHECKIN_YES_RESPONSE = "✅ *{title}* — выполнено!\n\n🔥 Стрик: {streak} дней\n✨ +{xp} XP\n\n_{quote}_"
COMMIT_CHECKIN_NO_RESPONSE = "Принято.\n\n_{quote}_"

# Полуночный sweep: обязательство осталось без ответа (Да/Нет/Напомнить позже)
# до конца дня — стрик сброшен автоматически, пользователь уведомляется в личку.
COMMIT_MISSED_MIDNIGHT_MSG = "🌙 *«{title}»* — обязанность не ждёт. Стрик сброшен, ответа не было.\n\nВ следующий раз постарайся проверить вовремя."

# Стрик-фриз сработал автоматически вместо честного "не успел ответить".
COMMIT_STREAK_FREEZE_USED_MSG = "❄️ *«{title}»* — ты не ответил вовремя, но твой ❄️ стрик-фриз спас серию из {streak} дней!\n\nФризов больше нет — в следующий раз отвечай сам."

GROUP_COMMITMENT_DONE = "📿 *{hero_name}* выполнил своё ежедневное обязательство: _{title}_."
GROUP_COMMITMENT_MISSED = "📿 Сегодня *{hero_name}* пропустил своё ежедневное обязательство: _{title}_."

# Цитаты в философии АнтиДумера. НЕ типичная мотивация ("никогда не сдавайся",
# "верь в себя") — см. PROGRESS.md. Выбор случайной цитаты — в bot/locales/common.py.

COMMITMENT_YES_QUOTES = [
    "Ты сдержал слово, которое дал только себе.",
    "Никто не видел этого утром. Но ты это сделал.",
    "Обещание, о котором не помнит никто, кроме тебя — выполнено.",
    "Ты не предал себя сегодня.",
    "Маленький шаг, но твой собственный.",
    "Гильдия узнает об этом позже. Ты уже знаешь сейчас.",
    "Сегодняшний ты сдержал слово вчерашнего.",
    "Это не подвиг. Это просто честность.",
    "Из таких дней и складывается путь, а не наоборот.",
    "Ты не искал оправданий. Ты просто сделал.",
    "Никакая награда не стоит больше, чем сдержанное слово.",
    "Ты снова выбрал не обманывать себя.",
    "Это не ради гильдии. Это ради того, кем ты хочешь быть.",
    "Скучный день. Честный день. Твой день.",
    "Стрик — это просто счётчик. Важнее то, что ты не соврал себе.",
    "Завтра будет решать завтрашний ты. Сегодня — сдержал.",
]

COMMITMENT_NO_QUOTES = [
    "Сегодня не получилось. Завтра попробуем снова.",
    "Один пропущенный день не определяет твой путь.",
    "Ты можешь изменить свои обязательства, но не забывай, что сам их выбрал.",
    "Это просто день. Не приговор.",
    "Никто не осудит тебя здесь. Кроме, может быть, тебя самого — и то не стоит.",
    "Стрик обнулился. Ты — нет.",
    "Гильдия видит правду, а не идеальную картину. Это тоже честность.",
    "Бывает. Вопрос не в том, что было сегодня, а в том, что будет завтра.",
    "Ты не обязан быть безупречным. Ты обязан быть честным.",
    "Пропуск — это факт, а не диагноз.",
    "Даже если не сегодня — путь никуда не делся.",
    "Не нужно оправдываться. Нужно просто вернуться завтра.",
    "Ты всё ещё тот, кто выбрал этот путь. Просто не сегодня.",
    "Один «нет» — это не отказ от цели. Это просто один день.",
    "Заметить правду о себе — уже не мало.",
    "Никто не заставлял тебя выбрать этот путь. Но и никто не запрещает продолжить.",
]
