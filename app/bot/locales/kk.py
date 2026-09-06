"""
Текст интерфейса. Баланс игры (пороги XP/репутации/наград) — в
app/domain/balance.py, здесь только локализованные названия и строки.
"""
from app.bot.locales import common

DIFFICULTY_LABELS = {'easy': '🟢 Жеңіл', 'medium': '🟡 Орташа', 'hard': '🔴 Қиын'}

LEVEL_NAMES = {
    1: 'Жаңадан келген', 2: 'Авантюрист', 3: 'Іздеуші', 4: 'Аңшы', 5: 'Аңыз',
    6: 'Ардагер', 7: 'Тәртіп Шебері', 8: 'Тәртіп Батыры', 9: 'Ерік Саяхатшысы',
    10: 'Өнімділік Рыцары', 11: 'Уақыт Күзетшісі', 12: 'Стратег', 13: 'Қолбасшы',
    14: 'Ерік Архоны', 15: 'Тәртіп Титаны', 16: 'Әдеттер Иесі', 17: 'Жоғарғы Күзетші',
    18: 'Мызғымас', 19: 'Назар Архимагы', 20: 'Аңызға Айналған Батыр', 21: 'Мифтік Саяхатшы',
    22: 'Өлмес', 23: 'Уақыт Иесі', 24: 'Тәртіп Аватары', 25: 'Тағдыр Жасаушы',
    26: 'Мәңгілік Күзетшісі', 27: 'Тәртіп Демиургі', 28: 'Абсолютті Ерік', 29: 'Аңыз Жаратылысы',
    30: 'Anti-Doomer Иесі',
}
REPUTATION_TITLE_NAMES = [
    'Жаңадан келген', 'Авантюрист', 'Іздеуші', 'Кешіктіруші аңшы', 'Гильдия аңызы',
    'Ар-намыс Күзетшісі', 'Қауымдастық Тірегі', 'Сенім Белгісі', 'Тірі Аңыз',
    'Гильдия Иконасы', 'Халық Дауысы',
]


def get_title(reputation: int) -> str:
    return common.get_title(REPUTATION_TITLE_NAMES, reputation)


def get_level_name(level: int) -> str:
    return common.get_level_name(LEVEL_NAMES, level)


CHOOSE_LANGUAGE="🌍 Тілді таңдаңыз:"
LANGUAGE_SET="✅ Тіл: Қазақша"
WELCOME_PRIVATE="⚔️ *Сәлем, жолаушы.*\n\nМен — Гильдия шебері Анти-Думер.\n\nБатырыңның аты қандай?\n_(Кейіпкер атын ойлап тап)_"
FREE_TEXT_INVALID = "🚫 Бұл жарамсыз (бос немесе тек арнайы таңбалар). Қайталап көр."
ASK_MOTIVATION="📜 *Аты жазылды.*\n\nКешіктіруді неге жеңгің келеді?"
ASK_GOAL="🔥 *Сөздер қабылданды.*\n\n*Негізгі мақсатыңды* айт.\n\n_(Нақты: «100 Shorts шығару»)_"
REGISTRATION_DONE="✅ *Рәсім аяқталды!*\n\nҚош келдің, *{hero_name}*!\n\n🎯 Мақсатың: _{main_goal}_\n\nГильдияңды таңда."
NO_GUILDS_AVAILABLE="🏰 *Гильдияда бірінші болуға болады!*\n\nГильдия дегеніміз — әдеттеріңді сен мен бот қана емес, достарың да көреді: стрикті сақтау оңайырақ, себебі біреу оны шынымен қадағалайды.\n\nБотты өз тобыңа қос — біреу сол жерде /join жазысымен гильдия өзі пайда болады.\n\nҚазір дайын емессің бе? Мәселе жоқ, жалғыз баста — гильдияны кез келген уақытта мәзірден қосуға болады."
GUILD_JOINED="⚔️ *«{guild_title}» гильдиясына қосылдың!*\n\nБірінші тапсырма жаса!"
ALREADY_IN_GUILD="⚔️ Сен бұл гильдияда бар."
ONBOARDING_STEP1="🎉 *Гильдияға қош келдің, {hero_name}!*\n\n⚔️ *1/3* — «📜 Жаңа тапсырма» басыңдар."
ONBOARDING_STEP2="📜 *2/3* — Тапсырма жаса, мерзім қой, дәлел жібер. Гильдия дауыс береді."
ONBOARDING_STEP3="🏆 *3/3* — Бедел, XP, Серия жина!\n\n*«📜 Жаңа тапсырма»!*"
GROUP_WELCOME_BOT="⚔️ *Гильдия шебері Анти-Думер сізді сәлемдейді.*\n\nҚосылу үшін 👉 @{bot_username}"
GROUP_NEW_MEMBER="⚔️ *Жаңа авантюрист келді.*\n\n*{hero_name}* жолын бастады.\n\n🎯 _{main_goal}_"
GROUP_NEW_QUEST="📜 *Жаңа тапсырма!*\n\n*{hero_name}*: *«{quest_title}»*\n\n{difficulty} | +{points} | +{xp} XP | {deadline}"
GROUP_QUEST_PENDING_REVIEW="📋 *Тапсырма растауды күтуде!*\n\n*{hero_name}*: *«{quest_title}»*\n\nДауыс беріңіздер:"
GROUP_QUEST_COMPLETED="🏆 *Расталды!*\n\n*{hero_name}*: *«{quest_title}»*\n\n+{points} | +{xp} XP | 🔥{streak}к | Дең.{level} — _{level_name}_"
GROUP_QUEST_FAILED="💔 *Орындалмады...*\n\n*{hero_name}*: *«{quest_title}»*\n\nГильдия қолдайды! 💪"
GROUP_QUEST_REJECTED="❌ *Қабылданбады.*\n\n*{hero_name}*, *«{quest_title}»* тексеруден өтпеді. Қайта көр!"
GROUP_DAILY_CHECKIN="☀️ *Күнделікті тексеру!*\n\nБүгін не жоспарлап отырсыздар?"
GROUP_WEEKLY_REPORT="📊 *«{guild_title}» апталық есебі*\n\n🏆 {hero_week} ({points_week})\n🔥 {streak_hero} ({streak}к)\n⚔️ {active_hero} ({quests_count})\n📜 {total_quests}"
ASK_QUEST_TITLE="📜 *Жаңа тапсырма*\n\nАтауы немесе үлгі:"
ASK_QUEST_DESC="📝 Сипатта — немесе /skip"
ASK_QUEST_DIFFICULTY="⚔️ Қиындықты таңда:"
ASK_QUEST_DEADLINE="⏳ Мерзім қанша уақыт?"
ASK_QUEST_DEADLINE_CUSTOM="Мысалы: `3д` немесе `12ч` немесе `2н`"
QUEST_TEMPLATES=["📹 Бейне жазу","📚 Кітап оқу","🏋️ Спортзал","💻 Код жазу","📝 Мақала","🎯 Басқа..."]
QUEST_CREATED="✅ *Тапсырма қабылданды!*\n\n*«{quest_title}»*\n{difficulty} | +{points} | +{xp} XP | {deadline}"
QUEST_DEADLINE_NOTIFICATION="⏳ *Уақыт аяқталды.*\n\n*«{quest_title}»*\n\nНәтиже туралы айтыңыз!"
QUEST_REMINDER_24H="⏰ *Еске салу!* *«{quest_title}»* — 1 күн қалды. 💪"
QUEST_REMINDER_1H="⚡ *Соңғы сағат!* *«{quest_title}»* 🔥"
ASK_PROOF="📸 Дәлеліңді жібер:\n— мәтін\n— фото (10 МБ дейін)\n— видео (50 МБ дейін)\n— файл (20 МБ дейін)"
QUEST_SENT_FOR_REVIEW="📋 *Дәлел жіберілді!*"
QUEST_COMPLETED_PRIVATE="🏆 *Құттықтаймын, {hero_name}!*\n\n*«{quest_title}»*\n+{points} | +{xp} XP | 🔥{streak}к | Дең.{level} — _{level_name}_"
QUEST_FAILED_PRIVATE="💪 *Бұл жолы болмады.* Дайынсың ба?"
QUEST_REJECTED_PRIVATE="❌ *Қабылданбады.* Тастама!"

# Жүлделер туралы хабарламалар
REWARD_SINGLE_TITLE = "🎉 Жаңа жүлде!\n\n🏆 Тақырып:\n{title_name}{description_line}\n\nОны таңдау үшін:\n/my_titles"
REWARD_SINGLE_CARD = "🎉 Жаңа жүлде!\n\n🛡 Жаңа карточка:\n{card_name}{description_line}\n\nОны таңдау үшін:\n/my_cards"
REWARD_MULTIPLE = "🎉 Сіз жаңа жүлделер алдыңыз!\n\n{items}\n\nИнвентарьды ашу:\n/my_titles\n/my_cards"
INVALID_DATE_FORMAT="❌ Қате. Мысалы: `3д` немесе `12ч`"
DEADLINE_IN_PAST="❌ Мерзім өткен уақытта болуы мүмкін емес."
NO_ACTIVE_QUESTS="📭 *Белсенді тапсырма жоқ.*\n\n«📜 Жаңа тапсырма» басыңдар!"
PROFILE_TEXT="👤 *Профиль*\n\n🗡 *{hero_name}*\n🎯 _{main_goal}_{extra_lines}\n\n⭐ {level} — _{level_name}_\n✨ {xp} XP\n📊 {reputation}\n🎖 _{title}_\n\n🔥 {current_streak}к (рекорд: {best_streak})\n\n✅ {quests_done} | ❌ {quests_failed}\n📅 {reg_date}\n\n{achievements_line}"
ACHIEVEMENTS_LINE="🏅 *Жетістіктер:* {achievements}"
NO_ACHIEVEMENTS="🏅 *Жетістік жоқ*"
ACHIEVEMENT_UNLOCKED_PRIVATE="🏅 *Жаңа жетістік!*\n\n{icon} *{name}*\n_{description}_"
ACHIEVEMENT_UNLOCKED_GROUP="🏅 *{hero_name}* жетістік алды!\n\n{icon} *{name}*"
ACHIEVEMENTS_CATALOG={"first_quest":{"icon":"⚔️","name":"Бірінші қадам","description":"Бірінші тапсырма"},"streak_3":{"icon":"🔥","name":"Жалын серия","description":"3 күн"},"streak_7":{"icon":"💫","name":"Темір ерік","description":"7 күн"},"streak_30":{"icon":"👑","name":"Тәртіп аңызы","description":"30 күн"},"quests_5":{"icon":"🗡️","name":"Тәжірибелі","description":"5 тапсырма"},"quests_10":{"icon":"🛡️","name":"Ардагер","description":"10 тапсырма"},"quests_25":{"icon":"🏆","name":"Батыр","description":"25 тапсырма"},"hard_quest":{"icon":"💎","name":"Батыл","description":"Қиын тапсырма"},"hard_quests_5":{"icon":"🐉","name":"Айдаһар аңшысы","description":"5 қиын"},"reputation_100":{"icon":"⭐","name":"Жұлдыз","description":"100 бедел"}}
LEADERBOARD_HEADER="🏆 *«{guild_title}» үздіктері*\n\n"
LEADERBOARD_ROW="{rank}. {medal} *{hero_name}* — {reputation} | Дең.{level} _{title}_\n"
LEADERBOARD_EMPTY="😔 Мүше жоқ."
MEDALS={1:"🥇",2:"🥈",3:"🥉"}

LEADERBOARD_MENU_HEADER = "🏆 *Лидерборд*\n"
LEADERBOARD_MENU_BTN = "🏆 Лидерборд"
LEADERBOARD_YOUR_GUILD_RANK = "📍 «{guild_title}» гильдиясындағы орның: *#{rank}* / {total}\n"
LEADERBOARD_NOT_IN_GUILD = "📍 Сен әлі гильдияда емессің.\n"
LEADERBOARD_XP_BTN = "🌍 XP бойынша Топ-10"
LEADERBOARD_REP_BTN = "🌍 Репутация бойынша Топ-10"
LEADERBOARD_BACK_BTN = "◀️ Артқа"
GLOBAL_LEADERBOARD_XP_HEADER = "🌍 *Жаhандық Топ-10 — XP бойынша*\n\n"
GLOBAL_LEADERBOARD_REP_HEADER = "🌍 *Жаhандық Топ-10 — репутация бойынша*\n\n"
GLOBAL_LEADERBOARD_XP_ROW = "{rank}. {medal} *{hero_name}* ({guild_name}) — {xp} XP | Дең.{level}\n"
GLOBAL_LEADERBOARD_REP_ROW = "{rank}. {medal} *{hero_name}* ({guild_name}) — {reputation} репутация | _{title}_\n"
GLOBAL_LEADERBOARD_NO_GUILD = "гильдиясыз"
HISTORY_HEADER="📖 *«{guild_title}» тарихы*\n\n"
HISTORY_EMPTY="📭 Оқиға жоқ."
HISTORY_EVENT_TEMPLATES={"new_member":"⚔️ *{hero_name}* қосылды","new_quest":"📜 *{hero_name}* тапсырма алды «{quest_title}»","quest_completed":"🏆 *{hero_name}* орындады «{quest_title}»","quest_failed":"💔 *{hero_name}* орындай алмады «{quest_title}»","quest_pending":"📋 *{hero_name}* жіберді «{quest_title}»","quest_rejected":"❌ *{hero_name}* қабылданбады «{quest_title}»","role_changed":"🛡 *{hero_name}* рөлі өзгертілді","team_quest":"⚔️ Топтық «{quest_title}»","achievement":"🏅 *{hero_name}* жетістік алды","commitment_done":"📿 *{hero_name}* міндеттемесін орындады «{quest_title}»","commitment_missed":"📿 *{hero_name}* міндеттемесін өткізіп алды «{quest_title}»"}
ROLE_OWNER="👑 Иесі"
ROLE_ADMIN="🛡 Әкімші"
ROLE_MEMBER="⚔️ Мүше"
ROLE_LABELS={"OWNER":ROLE_OWNER,"ADMIN":ROLE_ADMIN,"MEMBER":ROLE_MEMBER}
ROLE_ICONS={"OWNER":"👑","ADMIN":"🛡","MEMBER":"⚔️"}
GUILD_REGISTERED="⚔️ Гильдия *{title}* тіркелді!"
GUILD_ALREADY_EXISTS="⚔️ Гильдия *{title}* тіркелген!"
SELECT_ACTIVE_GUILD="⚔️ Белсенді гильдияны таңда:"
ACTIVE_GUILD_SET="✅ Белсенді гильдия: *{title}*"
VOTE_CONFIRM="✅ Растау"
VOTE_REJECT="❌ Қабылдамау"
VOTE_OWN_QUEST="⚠️ Өз тапсырмаңа дауыс бере алмайсың."
VOTE_ALREADY="⚠️ Дауыс бердің."
VOTE_REGISTERED="✅ Дауыс қабылданды!"
DONATE_MENU=("💎 *Anti-Doomer қолда*\n\n"
"*👤 Personal Premium* — {personal_price}⭐ / {personal_days} күн:\n"
"▸ Профиль мен көшбасшылар кестесінде атыңның жанында арнайы emoji\n"
"▸ Профильде жеке жазба (ұраны)\n"
"▸ Коллекцияда ерекше «Premium» картасы\n\n"
"*🏰 Guild Premium* — {guild_price}⭐ / {guild_days} күн (бүкіл гильдияға):\n"
"▸ Жетістік/сәтсіздік/қолдау/сериялық жеңіс үшін гильдияның өз GIF-тері — ортақ емес\n"
"▸ Көшбасшылар кестесі мен гильдия картасында 🏰 белгісі\n\n"
"*☕ Жай ғана қолдау* — кез келген сома, артықшылықсыз, жүректен.\n\n"
"Қолдау тәсілін таңда:")
DONATE_PERSONAL_PREMIUM_INFO="👑 *Жеке Premium*\n\n{days} күнге: 👑 белгісі, атақ, эмодзи, жазба\n\nБағасы: *{price} ⭐*"
DONATE_GUILD_PREMIUM_INFO="🏰 *Гильдия Premium*\n\n{days} күн: кастомды GIF, 🏰 белгісі\n\nБағасы: *{price} ⭐*"
DONATE_COFFEE_INFO="☕ *Авторларға кофе*\n\nСумманы таңда:"
PERSONAL_PREMIUM_ACTIVATED="👑 *Жеке Premium {until} дейін белсендірілді!*\n\nСен *Авантюристер қамқоршысысың*.\n\nПрофиліңді баптап көр:\n`/set_emoji` — өз белгің\n`/set_note мәтін` — профиліңдегі жеке жазба"
PERSONAL_PREMIUM_EXPIRING_SOON="⏳ *Жеке Premium жақында аяқталады!*\n\n*{until}* дейін белсенді.\n«💎 Қолдау» мәзірінен ұзарт."
PERSONAL_PREMIUM_EXPIRING_IN_DAYS="⏳ *Жеке Premium {days} күннен кейін аяқталады!*\n\n*{until}* дейін белсенді.\n«💎 Қолдау» мәзірінен ұзарт."
GUILD_PREMIUM_EXPIRING_IN_DAYS="⏳ *«{guild_title}» гильдиясының Premium-і {days} күннен кейін аяқталады!*\n\n*{until}* дейін белсенді.\nGIF-терді сақтап қалу үшін «💎 Қолдау» мәзірінен ұзартыңыз."
GUILD_PREMIUM_EXPIRED="🏰 *«{guild_title}» гильдиясының Premium-і аяқталды.*\n\nӨз GIF-теріңізге қолжетімділік уақытша жасырылған (ортақтары қолданылады). «💎 Қолдау» мәзірінен Premium-ды ұзартыңыз — GIF-теріңіз автоматты түрде қайта оралады."
PERSONAL_PREMIUM_EXPIRED="👑 *Жеке Premium мерзімі аяқталды.*\n\nЭмодзи мен жазбаны қайтару үшін «💎 Қолдау» мәзірінен ұзарт."
GUILD_PREMIUM_ACTIVATED="🏰 *Гильдия Premium!*\n\n*«{guild_title}»* — *{until}* дейін."
GUILD_PREMIUM_ANNOUNCED="🏰 *{hero_name}* гильдияны қолдады!\n\n*«{guild_title}»* Premium *{until}* дейін! 🎉"
DONATE_THANKS="🙏 *Рахмет, {hero_name}!*"
GUILD_MEMBERS_HEADER="⚔️ *«{guild_title}» мүшелері*\n\n"
GUILD_MEMBERS_EMPTY="😔 Мүше жоқ."
GUILD_MEMBER_ROW="{role_icon} *{hero_name}* — {title} | {reputation}\n"
HELP_TEXT="📖 *Анықтама*\n\n/start — тіркелу\n/help — анықтама\n/myid — ID\n/members — мүшелер\n/guild_info — гильдия\n/my_titles — атақтар\n/my_cards — карточкалар\n/settings — баптаулар\n/stats — статистика\n/cancel — болдырмау\n\n🟢 Жеңіл=+10/+15XP | 🟡 Орташа=+20/+35XP | 🔴 Қиын=+40/+70XP"
NOT_REGISTERED="👋 Тіркелмегенсің.\n\n/start жаз"
NOT_IN_GUILD="🏰 Әлі бірде-бір гильдияда емессің.\n\nБастау үшін:\n1. Ботты топқа қос.\n2. Топта /join жаз.\n3. Осы жерге қайта кел."
JOIN_GUILD_INSTRUCTIONS="🏰 Әлі бірде-бір гильдияда емессің.\n\nБастау үшін:\n1. Ботты топқа қос.\n2. Топта /join жаз.\n3. Осы жерге қайта кел."
JOIN_GUILD_BUTTON="🏰 Гильдияға қосыл"
JOIN_GUILD_ADD_BOT_BUTTON="➕ Ботты топқа қосу"
OPEN_PROFILE_BUTTON="👤 Профильді аш"
WELCOME_TO_GUILD_MESSAGE="🎉 Гильдияға қош келдің!\n\nЕнді можеш:\n• тапсырмалар жасау;\n• тапсырмаларды орындау;\n• жетістіктер алу;\n• гильдия өміріне қатысу."
ERROR_GENERIC="⚠️ Қате. Қайта көр."
REACTION_FIRE="🔥 Қолдау"
REACTION_MUSCLE="💪 Мотивация"
REACTION_LAUGH="😂 Қалжыңдау"

PROOF_TOO_LARGE = "❌ Файл тым үлкен (шегі: {kind} үшін {limit_mb} МБ).\n\nШағын файл немесе мәтіндік есеп жібер."
PROOF_KIND_PHOTO = "фотосуреттер"
PROOF_KIND_VIDEO = "видео"
PROOF_KIND_DOCUMENT = "құжаттар"

# ── Басты мәзір батырмалары (Reply-пернетақта) ──────────────────
MENU_NEW_QUEST     = "📜 Жаңа квест"
MENU_MY_QUESTS     = "🗡 Менің квесттерім"
MENU_LEADERBOARD   = "🏆 Көшбасшылар"
MENU_HISTORY       = "📖 Гильдия тарихы"
MENU_PROFILE       = "👤 Профиль"
MENU_STATS         = "📈 Статистика"
MENU_SUPPORT       = "💎 Қолдау"
MENU_HELP          = "❓ Көмек"
MENU_LEADERBOARD   = "🏆 Лидерборд"
MENU_SWITCH_GUILD  = "⚔️ Гильдияны ауыстыру"
MENU_SETTINGS      = "⚙️ Баптаулар"
MENU_GUILD         = "🏰 Гильдия"
PROFILE_SETTINGS_BTN = "⚙️ Баптаулар"
PROFILE_STATS_BTN = "📈 Статистика"
PROFILE_PETS_BTN = "🐾 Жануарлар мен жабдық"
PROFILE_REFERRALS_BTN = "👥 Рефералдар"
REFERRAL_INFO_HEADER = "👥 *Сенің рефералдарың*\n\nСенің сілтемең: {link}\n\nРастады: *{confirmed}* / {total} шақырылған\n_(растады = кемінде 1 квест орындады)_\n"
REFERRAL_CONFIRMED_MARK = "✅"
REFERRAL_PENDING_MARK = "⏳"
REFERRAL_ROW = "{status} {hero_name}\n"
PETS_COMING_SOON = "🐾 *Жануарлар мен жабдық*\n\nБұл бөлім жақында қосылады. Іргетасы дайын — тек мазмұны қалды."
GUILD_HISTORY_BTN = "📖 Тарих"
GUILD_SWITCH_BTN = "🔄 Гильдияны ауыстыру"

# ── Тіркелу: қосымша хабарлар ────────────────────────────────────
ALREADY_REGISTERED   = "⚔️ Сен тіркелгенсің, *{hero_name}*!\n\nТөмендегі мәзірді пайдалан."
REGISTRATION_ERROR   = "⚠️ Тіркелу қатесі. /start қайта көр.\n\n_{error}_"
JOIN_GUILD_ERROR     = "⚠️ Қосылу қатесі. /start қайта көр.\n\n_{error}_"
REGISTRATION_CANCELLED = "Тіркелу тоқтатылды. /start жаз"

# ── Баптаулар ─────────────────────────────────────────────────
SETTINGS_BTN_NAME     = "✏️ Батыр атын өзгерту"
SETTINGS_BTN_GOAL      = "🎯 Басты мақсатты өзгерту"
SETTINGS_BTN_LANG      = "🌍 Тілді өзгерту"
SETTINGS_BTN_CLOSE     = "❌ Жабу"
SETTINGS_MENU_TEXT     = "⚙️ *Баптаулар*\n\n🗡 Батыр: *{hero_name}*\n🎯 Мақсат: _{main_goal}_\n🌍 Тіл: {lang_label}\n\nНені өзгерткің келеді?"
SETTINGS_CLOSED        = "✅ Баптаулар жабылды."
SETTINGS_ASK_NAME      = "✏️ *Жаңа батыр атын енгіз:*\n_(немесе /cancel)_"
SETTINGS_ASK_GOAL      = "🎯 *Жаңа басты мақсатты енгіз:*\n_(немесе /cancel)_"
SETTINGS_ASK_LANG      = "🌍 *Тілді таңда:*"
SETTINGS_BACK          = "← Артқа"
SETTINGS_NAME_TOO_LONG = "❌ Максимум 100 таңба."
SETTINGS_GOAL_TOO_LONG = "❌ Максимум 500 таңба."
SETTINGS_NAME_CHANGED  = "✅ Аты өзгертілді:\n*{old_name}* → *{new_name}*"
SETTINGS_GOAL_CHANGED  = "✅ Мақсат жаңартылды:\n🎯 _{new_goal}_"
SETTINGS_LANG_CHANGED  = "✅ Тіл өзгертілді: {lang_label}"
SETTINGS_CANCELLED     = "❌ Өзгерістер тоқтатылды."

PROFILE_ROLE_WORD = "Рөл"
PROFILE_TITLE_WORD = "Атақ"
PROFILE_PATRON_LABEL = "Авантюристер қамқоршысы"

# ── Статистика ────────────────────────────────────────────────
STATS_TEXT = "📈 *Менің статистикам*\n\n🗡 Батыр: *{hero_name}*\n📅 Гильдияда: {reg_date}\n\n⭐ Деңгей: {level} — _{level_name}_\n{xp_line}\n📊 Репутация: {reputation}{next_title_line}\n\n🔥 Ағымдағы стрик: {current_streak} күн\n🏆 Рекорд: {best_streak} күн\n\n✅ Орындалды: {quests_done}\n❌ Сәтсіз: {quests_failed}\n📈 Табыс: *{rate}%*"
STATS_XP_LEFT      = "✨ XP: {xp} ({next_level}-деңгейге дейін: {xp_left} XP қалды)"
STATS_XP_MAX       = "✨ XP: {xp} (максималды деңгей!)"
STATS_NEXT_TITLE   = "\n🎖 «{title}»-ге дейін: {rep_left} ұпай қалды"

# ── Гильдия тарихы / құрамы ──────────────────────────────────────
HISTORY_HEADER       = "📖 *Гильдия тарихы «{guild_title}»*\n\n"
HISTORY_MEMBERS_WORD = "👥 *Құрамы:*\n"
HISTORY_OWNER_LINE   = "  👑 {owner_name} — {owner_label}\n"
HISTORY_ADMIN_LINE   = "  🛡 {admin_name} — {admin_label}\n"
HISTORY_MEMBER_COUNT = "  ⚔️ Мүшелер: {count}\n\n"
LABEL_OWNER          = "Иесі"
LABEL_ADMIN          = "Әкімші"
NO_OWNER_PLACEHOLDER = "—"
MEMBERS_HEADER       = "⚔️ *Гильдия құрамы «{guild_title}»*\n\n"

# ── guild_manage.py: управление гильдией ────────────────────────
GM_STATS_FORBIDDEN = "🛡 Статистиканы тек иесі мен әкімшілер көре алады."
GM_ONLY_OWNER_PROMOTE = "👑 Әкімшілерді тек иесі тағайындай алады."
GM_ONLY_OWNER_ROLES = "👑 Рөлдерді тек иесі өзгерте алады."
GM_PROMOTE_USAGE = "Пайдалану: `/promote Батыр_аты`"
GM_DEMOTE_USAGE = "Пайдалану: `/demote Батыр_аты`"
GM_HERO_NOT_FOUND_IN_GUILD = "❌ *{hero_name}* батыры гильдияда табылмады."
GM_HERO_NOT_FOUND = "❌ *{hero_name}* батыры табылмады."
GM_CANNOT_CHANGE_OWNER = "❌ Иесінің рөлін өзгертуге болмайды."
GM_CANNOT_DEMOTE = "❌ Тек Әкімшіні төмендетуге болады."
GM_PROMOTED = "🛡 *{hero_name}* енді гильдия Әкімшісі!"
GM_DEMOTED = "⚔️ *{hero_name}* енді гильдия Мүшесі."
GM_GUILD_INFO_TEXT = "🏰 *«{guild_title}» гильдиясы*{premium_line}\n\n👑 Иесі: *{owner_name}*\n👥 Мүшелер: *{member_count}*\n📜 Орындалған квесттер: *{total_quests}*\n📅 Құрылған: {created_at}\n\n🏆 *Топ-3:*\n{top3_text}"
GM_GUILD_PREMIUM_LINE = "\n🏰 *Premium* {until} дейін"
GM_TOP3_ROW = "  {medal} {hero_name} — {reputation} ұпай\n"
GM_TOP3_EMPTY = "  Деректер әлі жоқ"
GM_STATS_TEXT = "📊 *«{guild_title}» гильдия статистикасы*\n_(соңғы 7 күн)_\n\n👥 Мүшелер: *{member_count}*\n✅ Орындалған квесттер: *{completed_week}*\n❌ Сәтсіз квесттер: *{failed_week}*\n🔥 Орташа стрик: *{avg_streak} күн*\n\n😴 *3+ күн белсенді емес:*\n{inactive_names}"
GM_ALL_ACTIVE = "Барлығы белсенді 🎉"
GM_UPLOAD_PREMIUM_REQUIRED = "🏰 *Кастомды GIF тек гильдия Premium-мен қолжетімді.*\n\nБатырмасын бас: «{support_btn}»"
GM_UPLOAD_USAGE = "Пайдалану:\n`/upload_gif success` — жеңіс GIF\n`/upload_gif fail` — сәтсіздік GIF\n`/upload_gif support` — қолдау GIF"
GM_UPLOAD_TYPE_SUCCESS = "🏆 жеңіс"
GM_UPLOAD_TYPE_FAIL = "💔 сәтсіздік"
GM_UPLOAD_TYPE_SUPPORT = "💪 қолдау"
GM_UPLOAD_TYPE_CELEBRATION = "🎉 мереке (әр 5 қатарынан жеңіс сайын)"
GM_UPLOAD_PROMPT = "📤 *{label} GIF жүктеу*\n\nҚазір жүктелген: *{count}/{max}*\n\nКез келген Telegram анимациясын жібер — превью көрсетіп, растауды сұраймын.\nНемесе /cancel деп жаз."
GM_UPLOAD_NOT_ANIMATION = "❌ Бұл Telegram анимациясы емес. GIF, кірістірілген анимация немесе қысқа mp4 жібер."
GM_UPLOAD_CONFIRM_CAPTION = "📎 *{file_name}*\n\nБұл GIF-ті гильдия медиатекасына қосу керек пе?"
GM_UPLOAD_BTN_ADD = "✅ Медиатекаға қосу"
GM_UPLOAD_BTN_CANCEL = "❌ Бас тарту"
GM_UPLOAD_CANCELLED = "❌ Жүктеу тоқтатылды."
GM_UPLOAD_LIMIT_REACHED = "❌ Лимитке жетті — әр түр үшін максимум {max} GIF."
GM_UPLOAD_ADDED = "✅ *{file_name}* гильдия медиатекасына қосылды!"
GM_MYGIFS_FORBIDDEN = "🛡 Медиатека тек иесі мен әкімшілерге қолжетімді."
GM_MYGIFS_PREMIUM_REQUIRED = "🏰 Медиатека тек гильдия Premium-мен қолжетімді."
GM_MYGIFS_HEADER = "🎬 *«{guild_title}» гильдия медиатекасы*\n\n"
GM_MYGIFS_DELETE_HINT = "\nЖою үшін: `/delete_gif <id>`"
GM_DELETE_FORBIDDEN = "🛡 GIF-ті тек иесі мен әкімшілер жоя алады."
GM_DELETE_USAGE = "Пайдалану: `/delete_gif <id>`\n\nID-ды `/my_gifs`-тен қара"
GM_DELETE_DONE = "✅ GIF жойылды."
GM_DELETE_NOT_FOUND = "❌ GIF табылмады. ID-ды `/my_gifs` арқылы тексер"

# ── guild.py: регистрация/вступление в группе ────────────────────
GUILD_CMD_GROUP_ONLY = "Бұл команданы топта жазу керек."
JOIN_CMD_GROUP_ONLY = "Бұл команданы гильдия тобында жазу керек."
GUILD_NOT_REGISTERED_YET = "⚔️ Бұл топ әлі тіркелмеген.\n/register_guild деп жаз"
JOIN_NEED_PRIVATE_REGISTER = "⚔️ Алдымен ботта жеке чатта тіркел!\n@{bot_username} аш және /start жаз"
JOIN_ALREADY_MEMBER = "⚔️ *{hero_name}*, сен «{guild_title}» гильдиясындасың!\nБелсенді гильдия жаңартылды ✅"
JOIN_SUCCESS_GROUP = "⚔️ *{hero_name}* «{guild_title}» гильдиясына қосылды! ✅"

# ── inventory.py: титулы/карточки/emoji/заметка ──────────────────
INV_NOT_REGISTERED_SHORT = "Тіркелу үшін /start деп жаз."
INV_TITLES_EMPTY = "🎖 *Атақтар жинағың бос.*\n\nАтақтар гильдия ивенттеріне қатысу үшін беріледі."
INV_MY_TITLES_HEADER = "🎖 *Сенің атақтарың:*\n\n"
INV_SELECT_BTN = "«{name}» таңдау"
INV_TITLE_SET = "✅ Белсенді атақ: *«{name}»*"
INV_TITLE_NOT_FOUND = "❌ Атақ табылмады."
INV_CARDS_EMPTY = "🎴 *Карточкалар жинағың бос.*\n\nКарточкалар гильдия ивенттеріне қатысу үшін беріледі."
INV_MY_CARDS_HEADER = "🎴 *Сенің карточкаларың:*\n\n"
INV_CARD_SET = "✅ Белсенді карточка: *«{name}»*"
INV_CARD_NOT_FOUND = "❌ Карточка табылмады."
INV_EMOJI_PREMIUM_REQUIRED = "👑 Кастомды эмодзи тек *Жеке Premium*-мен қолжетімді.\n\n«{support_btn}» батырмасын бас."
INV_EMOJI_PROMPT = "⚔️ *Кастомды эмодзиіңді таңда:*\n\nОл профильде және рейтингте атыңның қасында көрінеді."
INV_EMOJI_INVALID = "❌ Рұқсат етілмеген эмодзи."
INV_EMOJI_SET = "✅ Кастомды эмодзиің: *{emoji}*"
INV_NOTE_PREMIUM_REQUIRED = "👑 Жеке жазба тек *Жеке Premium*-мен қолжетімді."
INV_NOTE_EMPTY_ERROR = "❌ Жазба бос болмауы керек.\nКоманданан кейін бірдеңе жаз, мысалы:\n`/set_note Сенің ұранның осында`"
INV_NOTE_SAVED = "✅ Жеке жазба сақталды:\n_{note}_"
INV_NOTE_TRUNCATED = "✂️ Жазба 60 таңбадан асып кетті — рұқсат етілген ұзындыққа дейін қысқарттым."
INV_NOTE_PROMPT = "📝 Команданан кейін жазбаны жаз:\n`/set_note Сенің ұранның осында` (60 таңбаға дейін)"

# ── donate.py: остальные строки ───────────────────────────────
DONATE_PERSONAL_ACTIVE_UNTIL = "👑 Жеке Premium — {until} дейін белсенді ✅"
DONATE_PERSONAL_ACTIVE = "👑 Жеке Premium — белсенді ✅"
DONATE_PERSONAL_BTN = "👑 Жеке Premium — {price} ⭐ / {days} күн"
DONATE_PERSONAL_EXTEND_BTN = "👑 Жеке Premium-ды ұзарту (+{days} күн) — {price} ⭐"
DONATE_GUILD_EXTEND_BTN = "🏰 Гильдия Premium ұзарту (+{days} күн) — {price} ⭐"
DONATE_GUILD_ACTIVE_UNTIL_BTN = "✅ Гильдия Premium {until} дейін белсенді"
DONATE_GUILD_BTN = "🏰 Гильдия Premium — {price} ⭐ / {days} күн"
DONATE_COFFEE_BTN = "☕ Авторларға кофе алып беру"
DONATE_PAY_STARS_BTN = "⭐ {price} Stars төлеу"
DONATE_BACK_BTN = "← Артқа"
DONATE_PERSONAL_ACTIVE_ALERT = "👑 Жеке Premium-ің {until} дейін белсенді!"
DONATE_PERSONAL_ACTIVE_ALERT_NO_DATE = "👑 Жеке Premium-ің қазірдің өзінде белсенді!"
DONATE_GUILD_ACTIVE_ALERT = "🏰 Гильдия Premium {until} дейін белсенді"
DONATE_GUILD_OWNER_ONLY = "🏰 Guild Premium-ды тек гильдия иесі сатып ала алады."
DONATE_COFFEE_15 = "☕ 15 ⭐"
DONATE_COFFEE_30 = "☕ 30 ⭐"
DONATE_COFFEE_50 = "☕ 50 ⭐"
DONATE_INVOICE_PERSONAL_TITLE = "👑 Жеке Premium — Anti-Doomer"
DONATE_INVOICE_PERSONAL_DESC = "{days} күнге Авантюристер қамқоршысы: эмодзи, жазба, белгі"
DONATE_INVOICE_PERSONAL_LABEL = "Жеке Premium"
DONATE_INVOICE_GUILD_TITLE = "🏰 Гильдия Premium — Anti-Doomer"
DONATE_INVOICE_GUILD_DESC = "{days} күнге бүкіл гильдия үшін кастомды GIF және бонустар"
DONATE_INVOICE_GUILD_LABEL = "Гильдия Premium"
DONATE_INVOICE_COFFEE_TITLE = "☕ Авторларға кофе — Anti-Doomer"
DONATE_INVOICE_COFFEE_DESC = "Жоба авторларын қолдау"
DONATE_INVOICE_COFFEE_LABEL = "Кофе"
DONATE_CARD_ADDED_CAPTION = "🎴 *«{card_name}» карточкасы жинағыңа қосылды!*\n\nБелсенді ет: /my_cards"

# ── quest.py: оставшиеся строки ───────────────────────────────
BTN_CANCEL = "❌ Бас тарту"
DEADLINE_IN_HOURS_0 = "0 сағ. кейін"
DEADLINE_IN_HOURS = "{hours} сағ. кейін"
DEADLINE_IN_DAYS = "{days} күн кейін"
QUEST_CREATION_CANCELLED = "❌ Квест құру тоқтатылды."
ACTION_CANCELLED = "❌ Әрекет тоқтатылды."
ASK_QUEST_TITLE_PLAIN = "📜 Квест атауын енгіз:"
DIFF_EASY_BTN = "🟢 Жеңіл (+10)"
DIFF_MEDIUM_BTN = "🟡 Орташа (+20)"
DIFF_HARD_BTN = "🔴 Қиын (+40)"
DL_1H_BTN = "⏰ 1 сағат"
DL_3H_BTN = "⏰ 3 сағат"
DL_6H_BTN = "⏰ 6 сағат"
DL_1D_BTN = "📅 1 күн"
DL_2D_BTN = "📅 2 күн"
DL_3D_BTN = "📅 3 күн"
DL_7D_BTN = "📅 1 апта"
DL_14D_BTN = "📅 2 апта"
DL_CUSTOM_BTN = "✏️ Өзіндік"
ASK_CUSTOM_DEADLINE = "✏️ Мерзімді енгіз:\n\n• Сағат: `12h`\n• Күн: `3d`\n• Апта: `2w`"
DEADLINE_PARSE_ERROR = "❌ Түсінбедім. Байқап көр:\n`3d` — 3 күн\n`12h` — 12 сағат\n`2w` — 2 апта"
DEADLINE_TOO_LONG = "❌ Максималды мерзім — 1 жыл."
CREATE_QUEST_BTN = "📜 Квест құру"
MY_QUESTS_HEADER = "🗡 *Белсенді квесттерің:*\n\n"
TIME_LEFT_HOURS = "{hours}сағ қалды"
TIME_LEFT_DAYS = "{days}к қалды"
TIME_OVERDUE = "мерзімі өтті"
QUEST_REP_XP_LINE = "+{points} реп | +{xp} XP | {time_left}\n\n"
FINISH_EARLY_BTN = "✅ «{title}» аяқтау"
SUPPORT_BTN = "💪 Қолдау"
NEED_VOTES_LINE = "\n\n_Керек дауыстар: {votes_needed}_"
PROOF_FROM = "{hero_name} дәлелі"
STREAK_CELEBRATION = "🎉 *{streak} қатарынан жеңіс!*"
TITLE_GRANTED_GROUP = "🎖 *{hero_name}* «{title_name}» атағын алды!"
REFERRAL_TITLE_GRANTED_MSG = "🎉 Сенің рефералың алғашқы квестін орындады! Сен титул алдың: *{title_name}*"
GM_TOP3_CARD_CAPTION = "🎴 *«{card_name}» карточкасы* гильдия топ-3 үшін!"
SUPPORT_ALREADY_SENT = "💪 Қолдау бұрын жіберілген!"
SUPPORT_SENT = "💪 Сен серігіңді қолдадың!"
SUPPORTED_BY_BTN = "💪 {voter_name} қолдады!"
MEMBER_FALLBACK = "Мүше"

HISTORY_EVENT_FALLBACK = "▸ Оқиға"

# ── Күнделікті міндеттемелер (Daily Commitments) ─────────────

MENU_COMMITMENTS = "📿 Міндеттемелер"

COMMIT_MENU_HEADER = "📿 *Сенің күнделікті міндеттемелерің*\n\n"
COMMIT_LIST_ITEM = "▸ *{title}* — 🔥 {streak} күн\n"
COMMIT_EMPTY = "📭 Әзірге бірде-бір күнделікті міндеттемең жоқ.\n\nБұл тапсырма немесе мерзімі бар іс емес — бұл сенің күнделікті өміріңді қалыптастыратын нәрсе."
COMMIT_LIMIT_REACHED = "⚠️ Бір уақытта ең көбі {limit} белсенді міндеттеме.\n\nБұл шектеу әдейі қойылған — бірден он әдетке таралу жұмыс істемейді. Жаңасын қосу үшін біреуін өшір."
COMMIT_ADD_BTN = "➕ Міндеттеме қосу"
COMMIT_ADD_ASK_TITLE = "📿 Міндеттемең қалай аталады?\n\nМысалы: _Ағылшын тілін үйрену_, _Жаттығу_, _Кітап оқу_."
COMMIT_ADD_ASK_DESC = "Қысқаша сипаттама қосқың келе ме? Жаз, немесе өткізіп жіберу үшін /skip жібер."
COMMIT_ADD_TITLE_TOO_LONG = "⚠️ Атауы тым ұзын (ең көбі 100 таңба). Қысқарақ жаз."
COMMIT_ADD_DESC_TOO_LONG = "⚠️ Сипаттама тым ұзын (ең көбі 300 таңба). Қысқарақ жаз."
COMMIT_CREATED = "✅ *«{title}»* міндеттемесі қосылды.\n\nБот күн сайын сағат 19:00-де осыны орындағаныңды сұрайды. Бұл жолды таңдауға сені ешкім мәжбүрлеген жоқ — бірақ таңдаған соң, өзіңе адал бол."
COMMIT_DELETE_BTN = "🗑 Өшіру"
COMMIT_DELETE_CONFIRM = "*«{title}»* міндеттемесін өшіру керек пе?\n\nТарих пен статистика сақталады, бірақ бот бұдан былай күн сайын сұрамайды."
COMMIT_DELETE_YES_BTN = "🗑 Иә, өшіру"
COMMIT_DELETE_NO_BTN = "Бас тарту"
COMMIT_DELETED = "🗑 *«{title}»* міндеттемесі өшірілді."
COMMIT_STATS_BTN = "📊 Статистика"
COMMIT_STATS_TEXT = (
    "📊 *Статистика: «{title}»*\n\n"
    "🔥 Ағымдағы серия: *{current_streak}* күн\n"
    "🏆 Үздік серия: *{best_streak}* күн\n"
    "✅ Барлығы орындалды: *{times_completed}* рет\n"
    "📈 Орындау пайызы: *{percentage}%*\n"
    "_(құрылғаннан бері — {days_since_created} күн бұрын)_"
)
COMMIT_BACK_BTN = "◀ Артқа"
COMMIT_DETAILS_HEADER = "📿 *«{title}»*{description_line}\n\n🔥 Серия: *{streak}* күн\n"

# ── Check-in ─────────────────────────────────────────────────

COMMIT_CHECKIN_QUESTION = "⏰ Күнделікті міндеттемеңді орындау уақыты келді.\n\nБүгін мынаны істедің бе: *{title}*?"
COMMIT_CHECKIN_YES_BTN = "✅ Иә"
COMMIT_CHECKIN_NO_BTN = "❌ Жоқ"
COMMIT_CHECKIN_SNOOZE_BTN = "⏳ Кейінірек еске салу"
COMMIT_SNOOZED_MSG = "⏳ Жарайды, бір сағаттан кейін еске саламын."
COMMIT_CHECKIN_STALE_BTN = "⌛ Бұл түйме ескірген — мәзірден міндеттемелерді қайта аш."
COMMIT_SNOOZE_REMINDER_QUESTION = "⏰ Уәде еткендей — еске саламын.\n\nМынаны істедің бе: *{title}*?"

COMMIT_CHECKIN_YES_RESPONSE = "✅ *{title}* — орындалды!\n\n🔥 Серия: {streak} күн\n✨ +{xp} XP\n\n_{quote}_"
COMMIT_CHECKIN_NO_RESPONSE = "Түсінікті.\n\n_{quote}_"

# Түн ортасындағы sweep: міндеттемеге күннің соңына дейін жауап берілмеді
# (Иә/Жоқ/Кейінірек еске салу) — серия автоматты түрде нөлденді, пайдаланушыға
# жеке хабарлама жіберіледі.
COMMIT_MISSED_MIDNIGHT_MSG = "🌙 *«{title}»* — міндеттеме күтпейді. Серия нөлденді, жауап берілмеді.\n\nКелесі жолы уақытында тексеруге тырыс."

# Серия мұздатқышы автоматты түрде іске қосылды, "уақытында жауап берілмеді" дегеннің орнына.
COMMIT_STREAK_FREEZE_USED_MSG = "❄️ *«{title}»* — уақытында жауап берілмеді, бірақ ❄️ серия мұздатқышың {streak} күндік серияңды сақтап қалды!\n\nМұздатқыш қалмады — келесі жолы өзің жауап бер."

GROUP_COMMITMENT_DONE = "📿 *{hero_name}* күнделікті міндеттемесін орындады: _{title}_."
GROUP_COMMITMENT_MISSED = "📿 Бүгін *{hero_name}* күнделікті міндеттемесін өткізіп алды: _{title}_."

COMMITMENT_YES_QUOTES = [
    "Сен тек өзің білетін уәдені орындадың.",
    "Мұны бүгін ешкім көрмеді. Бірақ сен істедің.",
    "Бүгін өзіңе опасыздық жасамадың.",
    "Кішкентай қадам, бірақ өзіңдікі.",
    "Гильдия мұны кейін біледі. Сен қазірден білесің.",
    "Бұл ерлік емес. Бұл жай ғана адалдық.",
    "Сылтау іздемедің. Жай істедің.",
    "Ешбір сыйлық орындалған уәдеден қымбат емес.",
    "Бұл гильдия үшін емес. Кім болғың келетіні үшін.",
    "Серия — жай сан. Маңыздысы — өзіңе өтірік айтпағаның.",
]

COMMITMENT_NO_QUOTES = [
    "Бүгін болмады. Ертең қайта көрейік.",
    "Өткізіп алған бір күн жолыңды анықтамайды.",
    "Міндеттемелеріңді өзгерте аласың, бірақ оларды өзің таңдағаныңды ұмытпа.",
    "Бұл жай ғана күн. Үкім емес.",
    "Мұнда сені ешкім айыптамайды.",
    "Серия нөлге түсті. Сен түскен жоқсың.",
    "Гильдия шындықты көреді, тамаша суретті емес. Бұл да адалдық.",
    "Болады бұндай. Мәселе бүгін не болғанында емес, ертең не болатынында.",
    "Мінсіз болу міндетті емес. Адал болу міндетті.",
    "Бүгін болмаса да, жол әлі сол жерде.",
]
