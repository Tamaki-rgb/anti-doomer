TITLES = [
    (0,   50,  "Recruit"),
    (51,  150, "Adventurer"),
    (151, 300, "Pathfinder"),
    (301, 600, "Procrastination Hunter"),
    (601, 999_999, "Guild Legend"),
]
LEVELS = {1: "Recruit", 2: "Adventurer", 3: "Pathfinder", 4: "Hunter", 5: "Legend"}
XP_PER_LEVEL = {1: 0, 2: 100, 3: 250, 4: 500, 5: 1000}
DIFFICULTY_LABELS = {"easy": "🟢 Easy", "medium": "🟡 Medium", "hard": "🔴 Hard"}
DIFFICULTY_POINTS = {"easy": 10, "medium": 20, "hard": 40}
DIFFICULTY_XP     = {"easy": 15, "medium": 35, "hard": 70}

def get_title(reputation: int) -> str:
    for low, high, title in TITLES:
        if low <= reputation <= high:
            return title
    return "Guild Legend"

def get_level_name(level: int) -> str:
    return LEVELS.get(level, "Legend")

CHOOSE_LANGUAGE = "🌍 Choose your language:"
LANGUAGE_SET = "✅ Language set: English"

WELCOME_PRIVATE = "⚔️ *Greetings, stranger.*\n\nI am Guildmaster Anti-Doomer.\n\nLet us begin your initiation. What is your hero's name?\n_(Create a character name)_"
ASK_MOTIVATION = "📜 *Name recorded.*\n\nWhy do you want to defeat procrastination?"
ASK_GOAL = "🔥 *Words accepted.*\n\nName your *main goal.*\n\n_(Be specific: «release 100 Shorts»)_"
REGISTRATION_DONE = "✅ *Initiation complete!*\n\nWelcome, *{hero_name}*!\n\n🎯 Your goal: _{main_goal}_\n\nNow choose your guild."
NO_GUILDS_AVAILABLE = "😔 *No guilds available yet.*\n\nAsk someone to add the bot to a Telegram group."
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
GROUP_QUEST_REJECTED = "❌ *Quest rejected by the guild.*\n\n*{hero_name}*, keep going and try again!"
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
ASK_PROOF = "📸 Great! Send your proof:\n— text report\n— photo\n— document/file"
QUEST_SENT_FOR_REVIEW = "📋 *Proof sent for guild review!*\n\nMembers will vote to confirm."
QUEST_COMPLETED_PRIVATE = "🏆 *Congratulations, {hero_name}!*\n\nQuest *«{quest_title}»* confirmed!\n\n✨ +{points} rep | +{xp} XP\n🔥 Streak: {streak} days\n📊 Level: {level} — _{level_name}_"
QUEST_FAILED_PRIVATE = "💪 *Quest not conquered this time.*\n\nEvery failure makes you wiser. Ready for the next one?"
QUEST_REJECTED_PRIVATE = "❌ *Quest rejected by the guild.*\n\nDon't give up — try again!"

# Reward notifications
REWARD_SINGLE_TITLE = "🎉 New reward!\n\n🏆 Title:\n{title_name}\n\nYou can select it with:\n/my_titles"
REWARD_SINGLE_CARD = "🎉 New reward!\n\n🛡 New card:\n{card_name}\n\nYou can select it with:\n/my_cards"
REWARD_MULTIPLE = "🎉 You received new rewards!\n\n{items}\n\nOpen inventory:\n/my_titles\n/my_cards"
INVALID_DATE_FORMAT = "❌ Wrong format. Try: `DD.MM.YYYY HH:MM`"
DEADLINE_IN_PAST = "❌ Deadline cannot be in the past."
NO_ACTIVE_QUESTS = "📭 *No active quests.*\n\nTap «📜 New Quest» to start!"

PROFILE_TEXT = "👤 *Adventurer Profile*\n\n🗡 Hero: *{hero_name}*\n🎯 Goal: _{main_goal}_\n\n⭐ Level: {level} — _{level_name}_\n✨ XP: {xp}\n📊 Reputation: {reputation}\n🎖 Title: _{title}_\n\n🔥 Streak: {current_streak} days (best: {best_streak})\n\n✅ Completed: {quests_done}\n❌ Failed: {quests_failed}\n\n{achievements_line}"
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

DONATE_MENU = "💎 *Support Anti-Doomer*\n\nChoose how to support us:"
DONATE_PREMIUM_INFO = "👑 *Premium Status*\n\nIncludes:\n— Unique «👑 Patron» title\n— Priority in leaderboard\n— Special profile badge\n\nPrice: *{price} ⭐ Telegram Stars*"
DONATE_COFFEE_INFO = "☕ *Buy the authors a coffee*\n\nWe build Anti-Doomer in our free time.\n\n💳 Card number:\n`{card_number}`\n\nAny amount is a huge motivation. Thank you! 🙏"
DONATE_THANKS = "🙏 *Thank you, {hero_name}!*\n\nYou supported Anti-Doomer.\nThe guild will not forget this deed!"
PREMIUM_ACTIVATED = "👑 *Premium activated!*\n\nYou are now a *Guild Patron*.\nSpecial badge added to your profile."

HELP_TEXT = "📖 *Adventurer's Handbook*\n\n*Commands:*\n/start — register\n/help — this help\n/cancel — cancel current action\n\n*Menu:*\n📜 *New Quest* — create a task\n🗡 *My Quests* — active quests\n🏆 *Leaders* — guild ranking\n📖 *History* — guild events\n👤 *Profile* — your stats\n⚔️ *Switch Guild* — change active guild\n💎 *Support* — donate & premium\n\n*Quest difficulties:*\n🟢 Easy = +10 rep, +15 XP\n🟡 Medium = +20 rep, +35 XP\n🔴 Hard = +40 rep, +70 XP"

REACTION_FIRE = "🔥 Support"
REACTION_MUSCLE = "💪 Motivate"
REACTION_LAUGH = "😂 Joke"
NOT_REGISTERED = "👋 You are not registered yet.\n\nType /start"
NOT_IN_GUILD = "🏰 You are not in any guild yet.\n\nTo get started:\n1. Add the bot to a group.\n2. Send /join in the group.\n3. Come back here."
JOIN_GUILD_INSTRUCTIONS = "🏰 You are not in any guild yet.\n\nTo get started:\n1. Add the bot to a group.\n2. Send /join in the group.\n3. Come back here."
JOIN_GUILD_BUTTON = "🏰 Join a guild"
OPEN_PROFILE_BUTTON = "👤 Open profile"
WELCOME_TO_GUILD_MESSAGE = "🎉 Welcome to the guild!\n\nYou can now:\n• create quests;\n• complete tasks;\n• earn achievements;\n• take part in guild life."
ERROR_GENERIC = "⚠️ Something went wrong. Please try again."

DONATE_PERSONAL_PREMIUM_INFO = "👑 *Personal Premium*\n\nYours forever:\n— 👑 badge in leaderboard\n— «Patron» title\n— Priority in guild history\n\nPrice: *{price} ⭐ Telegram Stars*"
DONATE_GUILD_PREMIUM_INFO = "🏰 *Guild Premium*\n\nFor the *entire guild* for {days} days:\n— Custom GIF packs\n— Upload your own GIFs with /upload_gif\n— Extended guild stats\n— 🏰 badge in guild name\n\nPrice: *{price} ⭐ Telegram Stars*\n_(Guild owner only)_"
DONATE_COFFEE_INFO = "☕ *Buy the authors a coffee*\n\nWe build Anti-Doomer in our free time.\n\nChoose an amount:"
PERSONAL_PREMIUM_ACTIVATED = "👑 *Personal Premium activated!*\n\nYou are now a *Guild Patron*.\n👑 badge added to your name."
GUILD_PREMIUM_ACTIVATED = "🏰 *Guild Premium activated!*\n\nGuild *«{guild_title}»* has Premium until *{until}*.\n\nUpload custom GIFs with /upload_gif success or /upload_gif fail"
GUILD_PREMIUM_ANNOUNCED = "🏰 *The guild got Premium status!*\n\n*{hero_name}* supported guild *«{guild_title}»*.\n\nPremium active until *{until}*. Custom GIFs incoming! 🎉"
GUILD_MEMBERS_HEADER = "⚔️ *Guild Members «{guild_title}»*\n\n"
GUILD_MEMBERS_EMPTY = "😔 No members in the guild yet."
GUILD_MEMBER_ROW = "{role_icon} *{hero_name}* — {title} | {reputation} pts\n"
ROLE_ICONS = {"OWNER": "👑", "ADMIN": "🛡", "MEMBER": "⚔️"}
