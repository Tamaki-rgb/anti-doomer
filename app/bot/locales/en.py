"""
Текст интерфейса. Баланс игры (пороги XP/репутации/наград) — в
app/domain/balance.py, здесь только локализованные названия и строки.
"""
from app.bot.locales import common

DIFFICULTY_LABELS = {'easy': '🟢 Easy', 'medium': '🟡 Medium', 'hard': '🔴 Hard'}

LEVEL_NAMES = {
    1: 'Recruit', 2: 'Adventurer', 3: 'Pathfinder', 4: 'Hunter', 5: 'Legend',
    6: 'Veteran', 7: 'Master of Discipline', 8: 'Hero of Order', 9: 'Wanderer of Will',
    10: 'Knight of Productivity', 11: 'Keeper of Time', 12: 'Strategist', 13: 'Warlord',
    14: 'Archon of Will', 15: 'Titan of Discipline', 16: 'Lord of Habits', 17: 'Supreme Guardian',
    18: 'Unbreakable', 19: 'Archmage of Focus', 20: 'Legendary Hero', 21: 'Mythical Wanderer',
    22: 'Immortal', 23: 'Lord of Time', 24: 'Avatar of Discipline', 25: 'Shaper of Destiny',
    26: 'Keeper of Eternity', 27: 'Demiurge of Order', 28: 'Absolute Will', 29: 'Being of Legend',
    30: 'Lord of Anti-Doomer',
}
REPUTATION_TITLE_NAMES = [
    'Recruit', 'Adventurer', 'Pathfinder', 'Procrastination Hunter', 'Guild Legend',
    'Keeper of Honor', 'Pillar of the Community', 'Symbol of Trust', 'Living Legend',
    'Icon of the Guild', 'Voice of the People',
]


def get_title(reputation: int) -> str:
    return common.get_title(REPUTATION_TITLE_NAMES, reputation)


def get_level_name(level: int) -> str:
    return common.get_level_name(LEVEL_NAMES, level)


CHOOSE_LANGUAGE = "🌍 Choose your language:"
LANGUAGE_SET = "✅ Language set: English"

WELCOME_PRIVATE = "⚔️ *Greetings, stranger.*\n\nI am Guildmaster Anti-Doomer.\n\nLet us begin your initiation. What is your hero's name?\n_(Create a character name)_"
FREE_TEXT_INVALID = "🚫 That input isn't valid (empty or only special characters). Please try again."
ASK_MOTIVATION = "📜 *Name recorded.*\n\nWhy do you want to defeat procrastination?"
ASK_GOAL = "🔥 *Words accepted.*\n\nName your *main goal.*\n\n_(Be specific: «release 100 Shorts»)_"
REGISTRATION_DONE = "✅ *Initiation complete!*\n\nWelcome, *{hero_name}*!\n\n🎯 Your goal: _{main_goal}_\n\nNow choose your guild."
NO_GUILDS_AVAILABLE = "🏰 *You could be the first in your guild!*\n\nA guild means your habits aren't just between you and the bot — your friends see them too, and a streak is easier to keep when someone's actually watching.\n\nAdd the bot to your group — the guild appears automatically as soon as someone sends /join there.\n\nNot ready yet? No problem, start solo — you can connect a guild anytime from the menu."
GUILD_JOINED = "⚔️ *You joined guild «{guild_title}»!*\n\nYour journey begins. Create your first quest!"
ALREADY_IN_GUILD = "⚔️ You are already in this guild."

ONBOARDING_STEP1 = "🎉 *Welcome to the guild, {hero_name}!*\n\n⚔️ *Step 1 of 3* — Create your first quest\n\nTap *«📜 New Quest»* in the menu below."
ONBOARDING_STEP2 = "📜 *Step 2 of 3* — How quests work\n\nSet a title, difficulty and deadline.\nWhen time is up, submit proof.\nGuild votes and you earn reputation + XP."
ONBOARDING_STEP3 = "🏆 *Step 3 of 3* — Grow with the guild\n\n📊 Reputation → unlocks titles\n✨ XP → raises level\n🔥 Streak → complete quests daily\n\n*Ready? Tap «📜 New Quest»!*"

GROUP_WELCOME_BOT = "⚔️ *Guildmaster Anti-Doomer welcomes you.*\n\nThis group is now a guild headquarters.\n\nTo join, message me 👉 @{bot_username}"
GROUP_NEW_MEMBER = "⚔️ *A new adventurer has arrived.*\n\n*{hero_name}* begins their journey.\n\n🎯 Main goal: _{main_goal}_"
GROUP_NEW_QUEST = "📜 *New quest accepted!*\n\n*{hero_name}* takes on:\n*«{quest_title}»*\n\n⚔️ Difficulty: {difficulty}\n💰 Reward: {points} rep | {xp} XP\n⏳ Deadline: {deadline}"
GROUP_QUEST_PENDING_REVIEW = "📋 *Quest awaiting guild confirmation!*\n\n*{hero_name}* claims completion:\n*«{quest_title}»*\n\nGuild members, please vote:"
GROUP_QUEST_COMPLETED = "🏆 *Quest confirmed by the guild!*\n\n*{hero_name}* completed:\n*«{quest_title}»*\n\n✨ Rep: +{points} | XP: +{xp}\n🔥 Streak: {streak} days\n📊 Level: {level} — _{level_name}_"
GROUP_QUEST_FAILED = "💔 *Quest was not conquered...*\n\n*{hero_name}* could not finish:\n*«{quest_title}»*\n\nThis is not the end — the guild supports you! 💪"
GROUP_QUEST_REJECTED = "❌ *Quest rejected by the guild.*\n\n*{hero_name}*, quest *«{quest_title}»* did not pass review. Keep going and try again!"
GROUP_DAILY_CHECKIN = "☀️ *Daily guild roll call!*\n\nAdventurers, what are your plans for today?\n\nReply to this message!"
GROUP_WEEKLY_REPORT = "📊 *Weekly report for guild «{guild_title}»*\n\n🏆 Hero of the week: *{hero_week}* ({points_week} pts)\n🔥 Best streak: *{streak_hero}* ({streak} days)\n⚔️ Most active: *{active_hero}* ({quests_count} quests)\n📜 Total quests completed: {total_quests}"

ASK_QUEST_TITLE = "📜 *New Quest*\n\nWhat is your quest called?\n\nOr choose a template:"
ASK_QUEST_DESC = "📝 Describe the quest — or type /skip."
ASK_QUEST_DIFFICULTY = "⚔️ Choose difficulty:"
ASK_QUEST_DEADLINE = "⏳ When is the deadline?"
ASK_QUEST_DEADLINE_CUSTOM = "Enter date manually:\n`DD.MM.YYYY HH:MM`\n\nExample: `25.12.2024 18:00`"
QUEST_TEMPLATES = ["📹 Record a video", "📚 Read a book", "🏋️ Go to gym", "💻 Write code", "📝 Write an article", "🎯 Other..."]
QUEST_CREATED = "✅ *Quest accepted!*\n\n*«{quest_title}»*\n⚔️ {difficulty} | 💰 +{points} rep | ✨ +{xp} XP\n⏳ Deadline: {deadline}"
QUEST_DEADLINE_NOTIFICATION = "⏳ *Time is up.*\n\nQuest: *«{quest_title}»*\n\nAdventurer, report your results!"
QUEST_REMINDER_24H = "⏰ *Reminder!*\n\nQuest *«{quest_title}»* deadline is in *1 day*.\n\nYou got this! 💪"
QUEST_REMINDER_1H = "⚡ *Last hour!*\n\nQuest *«{quest_title}»* ends in *1 hour*.\n\nGo! 🔥"
ASK_PROOF = "📸 Great! Send your proof:\n— text report\n— photo (up to 10 MB)\n— video (up to 50 MB)\n— document/file (up to 20 MB)"
QUEST_SENT_FOR_REVIEW = "📋 *Proof sent for guild review!*\n\nMembers will vote to confirm."
QUEST_COMPLETED_PRIVATE = "🏆 *Congratulations, {hero_name}!*\n\nQuest *«{quest_title}»* confirmed!\n\n✨ +{points} rep | +{xp} XP\n🔥 Streak: {streak} days\n📊 Level: {level} — _{level_name}_"
QUEST_FAILED_PRIVATE = "💪 *Quest not conquered this time.*\n\nEvery failure makes you wiser. Ready for the next one?"
QUEST_REJECTED_PRIVATE = "❌ *Quest rejected by the guild.*\n\nDon't give up — try again!"

# Reward notifications
REWARD_SINGLE_TITLE = "🎉 New reward!\n\n🏆 Title:\n{title_name}{description_line}\n\nYou can select it with:\n/my_titles"
REWARD_SINGLE_CARD = "🎉 New reward!\n\n🛡 New card:\n{card_name}{description_line}\n\nYou can select it with:\n/my_cards"
REWARD_MULTIPLE = "🎉 You received new rewards!\n\n{items}\n\nOpen inventory:\n/my_titles\n/my_cards"
INVALID_DATE_FORMAT = "❌ Wrong format. Try: `DD.MM.YYYY HH:MM`"
DEADLINE_IN_PAST = "❌ Deadline cannot be in the past."
NO_ACTIVE_QUESTS = "📭 *No active quests.*\n\nTap «📜 New Quest» to start!"

PROFILE_TEXT = "👤 *Adventurer Profile*\n\n🗡 Hero: *{hero_name}*\n🎯 Goal: _{main_goal}_{extra_lines}\n\n⭐ Level: {level} — _{level_name}_\n✨ XP: {xp}\n📊 Reputation: {reputation}\n🎖 Title: _{title}_\n\n🔥 Streak: {current_streak} days (best: {best_streak})\n\n✅ Completed: {quests_done}\n❌ Failed: {quests_failed}\n📅 Member since: {reg_date}\n\n{achievements_line}"
ACHIEVEMENTS_LINE = "🏅 *Achievements:* {achievements}"
NO_ACHIEVEMENTS = "🏅 *No achievements yet* — complete quests!"

ACHIEVEMENT_UNLOCKED_PRIVATE = "🏅 *New Achievement!*\n\n{icon} *{name}*\n_{description}_"
ACHIEVEMENT_UNLOCKED_GROUP = "🏅 *{hero_name}* earned an achievement!\n\n{icon} *{name}*"

ACHIEVEMENTS_CATALOG = {
    "first_quest": {"icon": "⚔️", "name": "First Step", "description": "Complete your first quest"},
    "streak_3": {"icon": "🔥", "name": "On Fire", "description": "3 days in a row"},
    "streak_7": {"icon": "💫", "name": "Iron Will", "description": "7 days without a break"},
    "streak_30": {"icon": "👑", "name": "Discipline Legend", "description": "30 days straight"},
    "quests_5": {"icon": "🗡️", "name": "Seasoned Adventurer", "description": "Completed 5 quests"},
    "quests_10": {"icon": "🛡️", "name": "Guild Veteran", "description": "Completed 10 quests"},
    "quests_25": {"icon": "🏆", "name": "Guild Hero", "description": "Completed 25 quests"},
    "hard_quest": {"icon": "💎", "name": "Daredevil", "description": "Completed a hard quest"},
    "hard_quests_5": {"icon": "🐉", "name": "Dragon Slayer", "description": "Completed 5 hard quests"},
    "reputation_100": {"icon": "⭐", "name": "Rising Star", "description": "Reached 100 reputation"},
}

LEADERBOARD_HEADER = "🏆 *Guild Leaderboard «{guild_title}»*\n\n"
LEADERBOARD_ROW = "{rank}. {medal} *{hero_name}* — {reputation} pts | Lv.{level} _{title}_\n"
LEADERBOARD_EMPTY = "😔 No members in the guild yet."
MEDALS = {1: "🥇", 2: "🥈", 3: "🥉"}

LEADERBOARD_MENU_HEADER = "🏆 *Leaderboard*\n"
LEADERBOARD_MENU_BTN = "🏆 Leaderboard"
LEADERBOARD_YOUR_GUILD_RANK = "📍 Your rank in guild «{guild_title}»: *#{rank}* of {total}\n"
LEADERBOARD_NOT_IN_GUILD = "📍 You're not in a guild yet.\n"
LEADERBOARD_XP_BTN = "🌍 Top-10 by XP"
LEADERBOARD_REP_BTN = "🌍 Top-10 by Reputation"
LEADERBOARD_BACK_BTN = "◀️ Back"
GLOBAL_LEADERBOARD_XP_HEADER = "🌍 *Global Top-10 — by XP*\n\n"
GLOBAL_LEADERBOARD_REP_HEADER = "🌍 *Global Top-10 — by Reputation*\n\n"
GLOBAL_LEADERBOARD_XP_ROW = "{rank}. {medal} *{hero_name}* ({guild_name}) — {xp} XP | Lv.{level}\n"
GLOBAL_LEADERBOARD_REP_ROW = "{rank}. {medal} *{hero_name}* ({guild_name}) — {reputation} rep | _{title}_\n"
GLOBAL_LEADERBOARD_NO_GUILD = "no guild"

HISTORY_HEADER = "📖 *Guild History «{guild_title}»*\n\n"
HISTORY_EMPTY = "📭 No events in the guild yet."
HISTORY_EVENT_TEMPLATES = {
    "new_member": "⚔️ *{hero_name}* joined the guild",
    "new_quest": "📜 *{hero_name}* took quest «{quest_title}»",
    "quest_completed": "🏆 *{hero_name}* completed «{quest_title}»",
    "quest_failed": "💔 *{hero_name}* failed «{quest_title}»",
    "quest_pending": "📋 *{hero_name}* submitted «{quest_title}» for review",
    "quest_rejected": "❌ *{hero_name}*'s quest «{quest_title}» was rejected",
    "role_changed": "🛡 *{hero_name}*'s role was changed",
    "team_quest": "⚔️ Team quest «{quest_title}» started",
    "achievement": "🏅 *{hero_name}* earned an achievement",
    "commitment_done": "📿 *{hero_name}* kept their commitment «{quest_title}»",
    "commitment_missed": "📿 *{hero_name}* missed their commitment «{quest_title}»",
}

ROLE_OWNER = "👑 Owner"
ROLE_ADMIN = "🛡 Admin"
ROLE_MEMBER = "⚔️ Member"
ROLE_LABELS = {"OWNER": ROLE_OWNER, "ADMIN": ROLE_ADMIN, "MEMBER": ROLE_MEMBER}
GUILD_REGISTERED = "⚔️ Guild *{title}* registered! You are the first owner."
GUILD_ALREADY_EXISTS = "⚔️ Guild *{title}* is already registered!"
SELECT_ACTIVE_GUILD = "⚔️ Choose your active guild:"
ACTIVE_GUILD_SET = "✅ Active guild: *{title}*"

VOTE_CONFIRM = "✅ Confirm"
VOTE_REJECT = "❌ Reject"
VOTE_OWN_QUEST = "⚠️ You cannot vote on your own quest."
VOTE_ALREADY = "⚠️ You already voted."
VOTE_REGISTERED = "✅ Vote registered!"

DONATE_MENU = (
    "💎 *Support Anti-Doomer*\n\n"
    "*👤 Personal Premium* — {personal_price}⭐ / {personal_days} days:\n"
    "▸ Custom emoji next to your name in profile & leaderboard\n"
    "▸ Personal note (motto) in your profile\n"
    "▸ Exclusive \"Premium\" card in your collection\n\n"
    "*🏰 Guild Premium* — {guild_price}⭐ / {guild_days} days (whole guild):\n"
    "▸ Custom guild GIFs for success/fail/support/win-streak celebrations — your own, not shared\n"
    "▸ 🏰 badge on the leaderboard and guild card\n\n"
    "*☕ Just support us* — any amount, no perks, purely from the heart.\n\n"
    "Choose how to support us:"
)
DONATE_THANKS = "🙏 *Thank you, {hero_name}!*\n\nYou supported Anti-Doomer.\nThe guild will not forget this deed!"

HELP_TEXT = "📖 *Adventurer's Handbook*\n\n*Commands:*\n/start — register\n/help — this help\n/cancel — cancel current action\n\n*Menu:*\n🗡 *My Quests* — active quests + create new\n📿 *Commitments* — daily commitments (not quests — lifestyle)\n🏰 *Guild* — leaderboard, history, switch guild\n👤 *Profile* — stats, settings, pets & gear\n💎 *Support* — donate & premium\n\n*Quest difficulties:*\n🟢 Easy = +10 rep, +15 XP\n🟡 Medium = +20 rep, +35 XP\n🔴 Hard = +40 rep, +70 XP"

REACTION_FIRE = "🔥 Support"
REACTION_MUSCLE = "💪 Motivate"
REACTION_LAUGH = "😂 Joke"
NOT_REGISTERED = "👋 You are not registered yet.\n\nType /start"
NOT_IN_GUILD = "🏰 You are not in any guild yet.\n\nTo get started:\n1. Add the bot to a group.\n2. Send /join in the group.\n3. Come back here."
JOIN_GUILD_INSTRUCTIONS = "🏰 You are not in any guild yet.\n\nTo get started:\n1. Add the bot to a group.\n2. Send /join in the group.\n3. Come back here."
JOIN_GUILD_BUTTON = "🏰 Join a guild"
JOIN_GUILD_ADD_BOT_BUTTON = "➕ Add bot to a group"
OPEN_PROFILE_BUTTON = "👤 Open profile"
WELCOME_TO_GUILD_MESSAGE = "🎉 Welcome to the guild!\n\nYou can now:\n• create quests;\n• complete tasks;\n• earn achievements;\n• take part in guild life."
ERROR_GENERIC = "⚠️ Something went wrong. Please try again."

DONATE_PERSONAL_PREMIUM_INFO = "👑 *Personal Premium*\n\nFor {days} days:\n— 👑 badge in leaderboard\n— «Patron» title\n— Priority in guild history\n\nCan be renewed after it ends.\n\nPrice: *{price} ⭐ Telegram Stars*"
DONATE_GUILD_PREMIUM_INFO = "🏰 *Guild Premium*\n\nFor the *entire guild* for {days} days:\n— Custom GIF packs\n— Upload your own GIFs with /upload_gif\n— Extended guild stats\n— 🏰 badge in guild name\n\nPrice: *{price} ⭐ Telegram Stars*\n_(Guild owner only)_"
DONATE_COFFEE_INFO = "☕ *Buy the authors a coffee*\n\nWe build Anti-Doomer in our free time.\n\nChoose an amount:"
PERSONAL_PREMIUM_ACTIVATED = "👑 *Personal Premium activated until {until}!*\n\nYou are now a *Guild Patron*.\n👑 badge added to your name.\n\nCustomize your profile:\n`/set_emoji` — your own badge instead of 👑\n`/set_note text` — personal note in your profile"
PERSONAL_PREMIUM_EXPIRING_SOON = "⏳ *Your Personal Premium is ending soon!*\n\nActive until *{until}*.\nRenew it in the «💎 Support» menu."
PERSONAL_PREMIUM_EXPIRING_IN_DAYS = "⏳ *Your Personal Premium ends in {days} day(s)!*\n\nActive until *{until}*.\nRenew it in the «💎 Support» menu."
GUILD_PREMIUM_EXPIRING_IN_DAYS = "⏳ *«{guild_title}» guild Premium ends in {days} day(s)!*\n\nActive until *{until}*.\nRenew it in the «💎 Support» menu to keep your custom GIFs."
GUILD_PREMIUM_EXPIRED = "🏰 *«{guild_title}» guild Premium has expired.*\n\nCustom GIFs are hidden for now (shared ones are used instead). Renew Premium in the «💎 Support» menu — your GIFs will come back automatically."
PERSONAL_PREMIUM_EXPIRED = "👑 *Your Personal Premium has expired.*\n\nYour custom emoji and note are hidden for now.\nRenew Premium in the «💎 Support» menu to get them back."
GUILD_PREMIUM_ACTIVATED = "🏰 *Guild Premium activated!*\n\nGuild *«{guild_title}»* has Premium until *{until}*.\n\nUpload custom GIFs with /upload_gif success or /upload_gif fail"
GUILD_PREMIUM_ANNOUNCED = "🏰 *The guild got Premium status!*\n\n*{hero_name}* supported guild *«{guild_title}»*.\n\nPremium active until *{until}*. Custom GIFs incoming! 🎉"
GUILD_MEMBERS_HEADER = "⚔️ *Guild Members «{guild_title}»*\n\n"
GUILD_MEMBERS_EMPTY = "😔 No members in the guild yet."
GUILD_MEMBER_ROW = "{role_icon} *{hero_name}* — {title} | {reputation} pts\n"
ROLE_ICONS = {"OWNER": "👑", "ADMIN": "🛡", "MEMBER": "⚔️"}

PROOF_TOO_LARGE = "❌ File too large (limit: {limit_mb} MB for {kind}).\n\nSend a smaller file or a text report."
PROOF_KIND_PHOTO = "photos"
PROOF_KIND_VIDEO = "videos"
PROOF_KIND_DOCUMENT = "documents"

# ── Main menu buttons (Reply keyboard) ──────────────────────────
MENU_NEW_QUEST     = "📜 New Quest"
MENU_MY_QUESTS     = "🗡 My Quests"
MENU_LEADERBOARD   = "🏆 Leaders"
MENU_HISTORY       = "📖 Guild History"
MENU_PROFILE       = "👤 Profile"
MENU_STATS         = "📈 Stats"
MENU_SUPPORT       = "💎 Support"
MENU_HELP          = "❓ Help"
MENU_LEADERBOARD   = "🏆 Leaderboard"
MENU_SWITCH_GUILD  = "⚔️ Switch Guild"
MENU_SETTINGS      = "⚙️ Settings"
MENU_GUILD         = "🏰 Guild"
PROFILE_SETTINGS_BTN = "⚙️ Settings"
PROFILE_STATS_BTN = "📈 Stats"
PROFILE_PETS_BTN = "🐾 Pets & Gear"
PROFILE_REFERRALS_BTN = "👥 Referrals"
REFERRAL_INFO_HEADER = "👥 *Your Referrals*\n\nYour link: {link}\n\nConfirmed: *{confirmed}* of {total} invited\n_(confirmed = completed at least 1 quest)_\n"
REFERRAL_CONFIRMED_MARK = "✅"
REFERRAL_PENDING_MARK = "⏳"
REFERRAL_ROW = "{status} {hero_name}\n"
PETS_COMING_SOON = "🐾 *Pets & Gear*\n\nThis section is coming soon. The foundation is already in place — just needs content."
GUILD_HISTORY_BTN = "📖 History"
GUILD_SWITCH_BTN = "🔄 Switch guild"

# ── Registration: extra messages ────────────────────────────────
ALREADY_REGISTERED   = "⚔️ You are already registered, *{hero_name}*!\n\nUse the menu below."
REGISTRATION_ERROR   = "⚠️ Registration error. Try /start again.\n\n_{error}_"
JOIN_GUILD_ERROR     = "⚠️ Error while joining. Try /start again.\n\n_{error}_"
REGISTRATION_CANCELLED = "Registration cancelled. Type /start"

# ── Settings ─────────────────────────────────────────────────
SETTINGS_BTN_NAME     = "✏️ Change hero name"
SETTINGS_BTN_GOAL      = "🎯 Change main goal"
SETTINGS_BTN_LANG      = "🌍 Change language"
SETTINGS_BTN_CLOSE     = "❌ Close"
SETTINGS_MENU_TEXT     = "⚙️ *Settings*\n\n🗡 Hero: *{hero_name}*\n🎯 Goal: _{main_goal}_\n🌍 Language: {lang_label}\n\nWhat do you want to change?"
SETTINGS_CLOSED        = "✅ Settings closed."
SETTINGS_ASK_NAME      = "✏️ *Enter new hero name:*\n_(or /cancel)_"
SETTINGS_ASK_GOAL      = "🎯 *Enter new main goal:*\n_(or /cancel)_"
SETTINGS_ASK_LANG      = "🌍 *Choose a language:*"
SETTINGS_BACK          = "← Back"
SETTINGS_NAME_TOO_LONG = "❌ 100 characters max."
SETTINGS_GOAL_TOO_LONG = "❌ 500 characters max."
SETTINGS_NAME_CHANGED  = "✅ Name changed:\n*{old_name}* → *{new_name}*"
SETTINGS_GOAL_CHANGED  = "✅ Goal updated:\n🎯 _{new_goal}_"
SETTINGS_LANG_CHANGED  = "✅ Language changed: {lang_label}"
SETTINGS_CANCELLED     = "❌ Changes cancelled."

PROFILE_ROLE_WORD = "Role"
PROFILE_TITLE_WORD = "Title"
PROFILE_PATRON_LABEL = "Patron of Adventurers"

# ── Stats ────────────────────────────────────────────────────
STATS_TEXT = "📈 *My Stats*\n\n🗡 Hero: *{hero_name}*\n📅 Member since: {reg_date}\n\n⭐ Level: {level} — _{level_name}_\n{xp_line}\n📊 Reputation: {reputation}{next_title_line}\n\n🔥 Current streak: {current_streak} days\n🏆 Best streak: {best_streak} days\n\n✅ Quests completed: {quests_done}\n❌ Failed: {quests_failed}\n📈 Success rate: *{rate}%*"
STATS_XP_LEFT      = "✨ XP: {xp} (to level {next_level}: {xp_left} XP left)"
STATS_XP_MAX       = "✨ XP: {xp} (max level!)"
STATS_NEXT_TITLE   = "\n🎖 To «{title}»: {rep_left} points left"

# ── Guild history / members ─────────────────────────────────────
HISTORY_HEADER       = "📖 *Guild History «{guild_title}»*\n\n"
HISTORY_MEMBERS_WORD = "👥 *Members:*\n"
HISTORY_OWNER_LINE   = "  👑 {owner_name} — {owner_label}\n"
HISTORY_ADMIN_LINE   = "  🛡 {admin_name} — {admin_label}\n"
HISTORY_MEMBER_COUNT = "  ⚔️ Members: {count}\n\n"
LABEL_OWNER          = "Owner"
LABEL_ADMIN          = "Admin"
NO_OWNER_PLACEHOLDER = "—"
MEMBERS_HEADER       = "⚔️ *Guild Members «{guild_title}»*\n\n"

# ── guild_manage.py: управление гильдией ────────────────────────
GM_STATS_FORBIDDEN = "🛡 Only the owner and admins can view statistics."
GM_ONLY_OWNER_PROMOTE = "👑 Only the owner can promote admins."
GM_ONLY_OWNER_ROLES = "👑 Only the owner can change roles."
GM_PROMOTE_USAGE = "Usage: `/promote Hero_Name`"
GM_DEMOTE_USAGE = "Usage: `/demote Hero_Name`"
GM_HERO_NOT_FOUND_IN_GUILD = "❌ Hero *{hero_name}* not found in the guild."
GM_HERO_NOT_FOUND = "❌ Hero *{hero_name}* not found."
GM_CANNOT_CHANGE_OWNER = "❌ Cannot change the owner's role."
GM_CANNOT_DEMOTE = "❌ You can only demote an Admin."
GM_PROMOTED = "🛡 *{hero_name}* is now a Guild Admin!"
GM_DEMOTED = "⚔️ *{hero_name}* is now a Guild Member."
GM_GUILD_INFO_TEXT = "🏰 *Guild «{guild_title}»*{premium_line}\n\n👑 Owner: *{owner_name}*\n👥 Members: *{member_count}*\n📜 Total quests completed: *{total_quests}*\n📅 Founded: {created_at}\n\n🏆 *Top 3:*\n{top3_text}"
GM_GUILD_PREMIUM_LINE = "\n🏰 *Premium* until {until}"
GM_TOP3_ROW = "  {medal} {hero_name} — {reputation} pts\n"
GM_TOP3_EMPTY = "  No data yet"
GM_STATS_TEXT = "📊 *Guild Stats «{guild_title}»*\n_(last 7 days)_\n\n👥 Members: *{member_count}*\n✅ Quests completed: *{completed_week}*\n❌ Quests failed: *{failed_week}*\n🔥 Average streak: *{avg_streak} days*\n\n😴 *Inactive 3+ days:*\n{inactive_names}"
GM_ALL_ACTIVE = "Everyone is active 🎉"
GM_UPLOAD_PREMIUM_REQUIRED = "🏰 *Custom GIFs require Guild Premium.*\n\nTap «{support_btn}» to learn more."
GM_UPLOAD_USAGE = "Usage:\n`/upload_gif success` — success GIFs\n`/upload_gif fail` — fail GIFs\n`/upload_gif support` — support GIFs"
GM_UPLOAD_TYPE_SUCCESS = "🏆 success"
GM_UPLOAD_TYPE_FAIL = "💔 fail"
GM_UPLOAD_TYPE_SUPPORT = "💪 support"
GM_UPLOAD_TYPE_CELEBRATION = "🎉 celebration (every 5 wins in a row)"
GM_UPLOAD_PROMPT = "📤 *Uploading {label} GIF*\n\nCurrently uploaded: *{count}/{max}*\n\nSend any Telegram animation — I'll show a preview and ask for confirmation.\nOr type /cancel to cancel."
GM_UPLOAD_NOT_ANIMATION = "❌ This isn't a Telegram animation. Send a GIF, a built-in animation, or a short mp4 animation."
GM_UPLOAD_CONFIRM_CAPTION = "📎 *{file_name}*\n\nAdd this GIF to the guild media library?"
GM_UPLOAD_BTN_ADD = "✅ Add to library"
GM_UPLOAD_BTN_CANCEL = "❌ Cancel"
GM_UPLOAD_CANCELLED = "❌ Upload cancelled."
GM_UPLOAD_LIMIT_REACHED = "❌ Limit reached — max {max} GIFs per type."
GM_UPLOAD_ADDED = "✅ *{file_name}* added to the guild media library!"
GM_MYGIFS_FORBIDDEN = "🛡 The media library is only available to the owner and admins."
GM_MYGIFS_PREMIUM_REQUIRED = "🏰 The media library requires Guild Premium."
GM_MYGIFS_HEADER = "🎬 *Guild Media Library «{guild_title}»*\n\n"
GM_MYGIFS_DELETE_HINT = "\nTo delete: `/delete_gif <id>`"
GM_DELETE_FORBIDDEN = "🛡 Only the owner and admins can delete GIFs."
GM_DELETE_USAGE = "Usage: `/delete_gif <id>`\n\nSee the ID in `/my_gifs`"
GM_DELETE_DONE = "✅ GIF deleted."
GM_DELETE_NOT_FOUND = "❌ GIF not found. Check the ID via `/my_gifs`"

# ── guild.py: регистрация/вступление в группе ────────────────────
GUILD_CMD_GROUP_ONLY = "This command must be used in a group."
JOIN_CMD_GROUP_ONLY = "This command must be used in the guild group."
GUILD_NOT_REGISTERED_YET = "⚔️ This group is not registered yet.\nType /register_guild"
JOIN_NEED_PRIVATE_REGISTER = "⚔️ First register with the bot in a private chat!\nOpen @{bot_username} and type /start"
JOIN_ALREADY_MEMBER = "⚔️ *{hero_name}*, you are already in the guild «{guild_title}»!\nActive guild updated ✅"
JOIN_SUCCESS_GROUP = "⚔️ *{hero_name}* joined the guild «{guild_title}»! ✅"

# ── inventory.py: титулы/карточки/emoji/заметка ──────────────────
INV_NOT_REGISTERED_SHORT = "Type /start to register."
INV_TITLES_EMPTY = "🎖 *Your title collection is empty.*\n\nTitles are awarded for participating in guild events and contests."
INV_MY_TITLES_HEADER = "🎖 *Your titles:*\n\n"
INV_SELECT_BTN = "Select «{name}»"
INV_TITLE_SET = "✅ Active title: *«{name}»*"
INV_TITLE_NOT_FOUND = "❌ Title not found."
INV_CARDS_EMPTY = "🎴 *Your card collection is empty.*\n\nCards are awarded for participating in guild events."
INV_MY_CARDS_HEADER = "🎴 *Your cards:*\n\n"
INV_CARD_SET = "✅ Active card: *«{name}»*"
INV_CARD_NOT_FOUND = "❌ Card not found."
INV_EMOJI_PREMIUM_REQUIRED = "👑 Custom emoji requires *Personal Premium*.\n\nTap «{support_btn}» to learn more."
INV_EMOJI_PROMPT = "⚔️ *Choose your custom emoji:*\n\nIt will appear next to your name in the profile and leaderboard."
INV_EMOJI_INVALID = "❌ Invalid emoji."
INV_EMOJI_SET = "✅ Your custom emoji: *{emoji}*"
INV_NOTE_PREMIUM_REQUIRED = "👑 Personal note requires *Personal Premium*."
INV_NOTE_EMPTY_ERROR = "❌ The note cannot be empty.\nWrite something after the command, e.g.:\n`/set_note Your motto here`"
INV_NOTE_SAVED = "✅ Personal note saved:\n_{note}_"
INV_NOTE_TRUNCATED = "✂️ Your note was longer than 60 characters — trimmed it to fit."
INV_NOTE_PROMPT = "📝 Write your note after the command:\n`/set_note Your motto here` (up to 60 characters)"

# ── donate.py: остальные строки ───────────────────────────────
DONATE_PERSONAL_ACTIVE_UNTIL = "👑 Personal Premium — active until {until} ✅"
DONATE_PERSONAL_ACTIVE = "👑 Personal Premium — active ✅"
DONATE_PERSONAL_BTN = "👑 Personal Premium — {price} ⭐ / {days} days"
DONATE_PERSONAL_EXTEND_BTN = "👑 Extend Personal Premium (+{days} days) — {price} ⭐"
DONATE_GUILD_EXTEND_BTN = "🏰 Extend Guild Premium (+{days} days) — {price} ⭐"
DONATE_GUILD_ACTIVE_UNTIL_BTN = "✅ Guild Premium active until {until}"
DONATE_GUILD_BTN = "🏰 Guild Premium — {price} ⭐ / {days} days"
DONATE_COFFEE_BTN = "☕ Buy the authors a coffee"
DONATE_PAY_STARS_BTN = "⭐ Pay {price} Stars"
DONATE_BACK_BTN = "← Back"
DONATE_PERSONAL_ACTIVE_ALERT = "👑 Your Personal Premium is active until {until}!"
DONATE_PERSONAL_ACTIVE_ALERT_NO_DATE = "👑 Your Personal Premium is already active!"
DONATE_GUILD_ACTIVE_ALERT = "🏰 Guild Premium is active until {until}"
DONATE_GUILD_OWNER_ONLY = "🏰 Only the guild owner can buy Guild Premium."
DONATE_COFFEE_15 = "☕ 15 ⭐"
DONATE_COFFEE_30 = "☕ 30 ⭐"
DONATE_COFFEE_50 = "☕ 50 ⭐"
DONATE_INVOICE_PERSONAL_TITLE = "👑 Personal Premium — Anti-Doomer"
DONATE_INVOICE_PERSONAL_DESC = "Patron of Adventurers for {days} days: emoji, note, badge"
DONATE_INVOICE_PERSONAL_LABEL = "Personal Premium"
DONATE_INVOICE_GUILD_TITLE = "🏰 Guild Premium — Anti-Doomer"
DONATE_INVOICE_GUILD_DESC = "Custom GIFs and perks for the whole guild for {days} days"
DONATE_INVOICE_GUILD_LABEL = "Guild Premium"
DONATE_INVOICE_COFFEE_TITLE = "☕ Coffee for the authors — Anti-Doomer"
DONATE_INVOICE_COFFEE_DESC = "Support for the project's authors"
DONATE_INVOICE_COFFEE_LABEL = "Coffee"
DONATE_CARD_ADDED_CAPTION = "🎴 *Card «{card_name}» added to your collection!*\n\nSet it active: /my_cards"

# ── quest.py: оставшиеся строки ───────────────────────────────
BTN_CANCEL = "❌ Cancel"
DEADLINE_IN_HOURS_0 = "in 0h"
DEADLINE_IN_HOURS = "in {hours}h"
DEADLINE_IN_DAYS = "in {days}d"
QUEST_CREATION_CANCELLED = "❌ Quest creation cancelled."
ACTION_CANCELLED = "❌ Action cancelled."
ASK_QUEST_TITLE_PLAIN = "📜 Enter the quest title:"
DIFF_EASY_BTN = "🟢 Easy (+10)"
DIFF_MEDIUM_BTN = "🟡 Medium (+20)"
DIFF_HARD_BTN = "🔴 Hard (+40)"
DL_1H_BTN = "⏰ 1 hour"
DL_3H_BTN = "⏰ 3 hours"
DL_6H_BTN = "⏰ 6 hours"
DL_1D_BTN = "📅 1 day"
DL_2D_BTN = "📅 2 days"
DL_3D_BTN = "📅 3 days"
DL_7D_BTN = "📅 1 week"
DL_14D_BTN = "📅 2 weeks"
DL_CUSTOM_BTN = "✏️ Custom"
ASK_CUSTOM_DEADLINE = "✏️ Enter the deadline:\n\n• Hours: `12h`\n• Days: `3d`\n• Weeks: `2w`"
DEADLINE_PARSE_ERROR = "❌ Didn't understand. Try:\n`3d` — 3 days\n`12h` — 12 hours\n`2w` — 2 weeks"
DEADLINE_TOO_LONG = "❌ Maximum deadline is 1 year."
CREATE_QUEST_BTN = "📜 Create Quest"
MY_QUESTS_HEADER = "🗡 *Your active quests:*\n\n"
TIME_LEFT_HOURS = "{hours}h left"
TIME_LEFT_DAYS = "{days}d left"
TIME_OVERDUE = "overdue"
QUEST_REP_XP_LINE = "+{points} rep | +{xp} XP | {time_left}\n\n"
FINISH_EARLY_BTN = "✅ Finish «{title}»"
SUPPORT_BTN = "💪 Support"
NEED_VOTES_LINE = "\n\n_Votes needed: {votes_needed}_"
PROOF_FROM = "Proof from {hero_name}"
STREAK_CELEBRATION = "🎉 *{streak} wins in a row!*"
TITLE_GRANTED_GROUP = "🎖 *{hero_name}* earned the title «{title_name}»!"
REFERRAL_TITLE_GRANTED_MSG = "🎉 Your referral completed their first quest! You earned the title: *{title_name}*"
GM_TOP3_CARD_CAPTION = "🎴 *Card «{card_name}»* for top-3 in the guild!"
SUPPORT_ALREADY_SENT = "💪 Support was already sent!"
SUPPORT_SENT = "💪 You supported your teammate!"
SUPPORTED_BY_BTN = "💪 {voter_name} supported!"
MEMBER_FALLBACK = "Member"

HISTORY_EVENT_FALLBACK = "▸ Event"

# ── Daily Commitments ─────────────────────────────────────────

MENU_COMMITMENTS = "📿 Commitments"

COMMIT_MENU_HEADER = "📿 *Your daily commitments*\n\n"
COMMIT_LIST_ITEM = "▸ *{title}* — 🔥 {streak} days\n"
COMMIT_EMPTY = "📭 You don't have any daily commitments yet.\n\nThis isn't a quest or a task with a deadline — it's what shapes your day-to-day life."
COMMIT_LIMIT_REACHED = "⚠️ Maximum {limit} active commitments at a time.\n\nThis limit is intentional — spreading yourself across a dozen habits at once doesn't work. Delete one if you want to add another."
COMMIT_ADD_BTN = "➕ Add commitment"
COMMIT_ADD_ASK_TITLE = "📿 What's your commitment called?\n\nFor example: _Learn English_, _Work out_, _Read a book_."
COMMIT_ADD_ASK_DESC = "Want to add a short description? Type it, or send /skip to skip."
COMMIT_ADD_TITLE_TOO_LONG = "⚠️ The name is too long (max 100 characters). Try something shorter."
COMMIT_ADD_DESC_TOO_LONG = "⚠️ The description is too long (max 300 characters). Try something shorter."
COMMIT_CREATED = "✅ Commitment *«{title}»* added.\n\nEvery day at 19:00 the bot will ask whether you kept it. No one made you choose this path — but since you did, be honest with yourself."
COMMIT_DELETE_BTN = "🗑 Delete"
COMMIT_DELETE_CONFIRM = "Delete commitment *«{title}»*?\n\nHistory and stats will be kept, but the bot will stop asking about it every day."
COMMIT_DELETE_YES_BTN = "🗑 Yes, delete"
COMMIT_DELETE_NO_BTN = "Cancel"
COMMIT_DELETED = "🗑 Commitment *«{title}»* deleted."
COMMIT_STATS_BTN = "📊 Stats"
COMMIT_STATS_TEXT = (
    "📊 *Stats: «{title}»*\n\n"
    "🔥 Current streak: *{current_streak}* days\n"
    "🏆 Best streak: *{best_streak}* days\n"
    "✅ Completed total: *{times_completed}* times\n"
    "📈 Completion rate: *{percentage}%*\n"
    "_(since creation — {days_since_created} days ago)_"
)
COMMIT_BACK_BTN = "◀ Back"
COMMIT_DETAILS_HEADER = "📿 *«{title}»*{description_line}\n\n🔥 Streak: *{streak}* days\n"

# ── Check-in ─────────────────────────────────────────────────

COMMIT_CHECKIN_QUESTION = "⏰ Time for your daily commitment.\n\nDid you do it today: *{title}*?"
COMMIT_CHECKIN_YES_BTN = "✅ Yes"
COMMIT_CHECKIN_NO_BTN = "❌ No"
COMMIT_CHECKIN_SNOOZE_BTN = "⏳ Remind me later"
COMMIT_SNOOZED_MSG = "⏳ Okay, I'll remind you in an hour."
COMMIT_CHECKIN_STALE_BTN = "⌛ This button is outdated — open your commitments again from the menu."
COMMIT_SNOOZE_REMINDER_QUESTION = "⏰ As promised — here's your reminder.\n\nDid you do: *{title}*?"

COMMIT_CHECKIN_YES_RESPONSE = "✅ *{title}* — done!\n\n🔥 Streak: {streak} days\n✨ +{xp} XP\n\n_{quote}_"
COMMIT_CHECKIN_NO_RESPONSE = "Got it.\n\n_{quote}_"

# Midnight sweep: the commitment was left unanswered (Yes/No/Snooze) until
# end of day — streak reset automatically, user notified via DM.
COMMIT_MISSED_MIDNIGHT_MSG = "🌙 *«{title}»* — the commitment doesn't wait. Streak reset, no answer was given.\n\nTry to check in on time next time."

# The streak freeze auto-activated instead of an honest "didn't answer in time".
COMMIT_STREAK_FREEZE_USED_MSG = "❄️ *«{title}»* — you didn't answer in time, but your ❄️ streak freeze saved your {streak}-day streak!\n\nNo freezes left — answer yourself next time."

GROUP_COMMITMENT_DONE = "📿 *{hero_name}* kept their daily commitment: _{title}_."
GROUP_COMMITMENT_MISSED = "📿 Today *{hero_name}* missed their daily commitment: _{title}_."

COMMITMENT_YES_QUOTES = [
    "You kept a promise no one but you was watching.",
    "Nobody saw it this morning. But you did it anyway.",
    "A promise no one remembers but you — kept.",
    "You didn't betray yourself today.",
    "A small step, but it was yours.",
    "The guild will find out later. You already know now.",
    "Today's you kept yesterday's word.",
    "This isn't heroic. It's just honesty.",
    "Days like this are what a path is made of — not the other way around.",
    "You didn't look for excuses. You just did it.",
    "No reward is worth more than a kept promise.",
    "You chose, again, not to lie to yourself.",
    "This isn't for the guild. It's for who you want to be.",
    "A boring day. An honest day. Your day.",
    "A streak is just a number. What matters is you didn't lie to yourself.",
    "Tomorrow's decisions belong to tomorrow's you. Today, you kept your word.",
]

COMMITMENT_NO_QUOTES = [
    "It didn't work out today. We'll try again tomorrow.",
    "One missed day doesn't define your path.",
    "You can change your commitments, but don't forget you chose them yourself.",
    "It's just a day. Not a verdict.",
    "No one here will judge you. And even you shouldn't, really.",
    "The streak reset. You didn't.",
    "The guild sees the truth, not a perfect picture. That's honesty too.",
    "It happens. The question isn't what happened today, but what happens tomorrow.",
    "You don't have to be flawless. You have to be honest.",
    "A miss is a fact, not a verdict on who you are.",
    "Even if not today — the path hasn't gone anywhere.",
    "No need to justify it. Just come back tomorrow.",
    "You're still the person who chose this path. Just not today.",
    "One \"no\" isn't giving up on the goal. It's just one day.",
    "Noticing the truth about yourself is already something.",
    "No one made you choose this path. And no one's stopping you from continuing it.",
]
