TITLES = [
    (0,   50,  "Acemi"),
    (51,  150, "Maceracı"),
    (151, 300, "İzci"),
    (301, 600, "Erteleme Avcısı"),
    (601, 999_999, "Lonca Efsanesi"),
]
LEVELS = {1: "Acemi", 2: "Maceracı", 3: "İzci", 4: "Avcı", 5: "Efsane"}
XP_PER_LEVEL = {1: 0, 2: 100, 3: 250, 4: 500, 5: 1000}
DIFFICULTY_LABELS = {"easy": "🟢 Kolay", "medium": "🟡 Orta", "hard": "🔴 Zor"}
DIFFICULTY_POINTS = {"easy": 10, "medium": 20, "hard": 40}
DIFFICULTY_XP     = {"easy": 15, "medium": 35, "hard": 70}

def get_title(reputation: int) -> str:
    for low, high, title in TITLES:
        if low <= reputation <= high:
            return title
    return "Lonca Efsanesi"

def get_level_name(level: int) -> str:
    return LEVELS.get(level, "Efsane")

CHOOSE_LANGUAGE = "🌍 Dil seçin:"
LANGUAGE_SET = "✅ Dil ayarlandı: Türkçe"

WELCOME_PRIVATE = "⚔️ *Merhaba, yabancı.*\n\nBen Lonca Ustası Anti-Doomer.\n\nTören başlıyor. Kahramanının adı ne?\n_(Bir karakter adı oluştur)_"
ASK_MOTIVATION = "📜 *Ad kaydedildi.*\n\nNeden ertelemeyi yenmek istiyorsun?"
ASK_GOAL = "🔥 *Sözler kabul edildi.*\n\n*Ana hedefini* söyle.\n\n_(Somut ol: «100 Shorts yayınla»)_"
REGISTRATION_DONE = "✅ *Tören tamamlandı!*\n\nHoş geldin, *{hero_name}*!\n\n🎯 Hedefin: _{main_goal}_\n\nŞimdi loncanı seç."
NO_GUILDS_AVAILABLE = "😔 *Henüz lonca yok.*\n\nBirinden botu bir Telegram grubuna eklemesini iste."
GUILD_JOINED = "⚔️ *«{guild_title}» loncasına katıldın!*\n\nYolculuğun başladı. İlk görevi oluştur!"
ALREADY_IN_GUILD = "⚔️ Zaten bu loncadasın."

ONBOARDING_STEP1 = "🎉 *Loncaya hoş geldin, {hero_name}!*\n\n⚔️ *Adım 1/3* — İlk görevini oluştur\n\nAşağıdaki menüden *«📜 Yeni Görev»* düğmesine bas."
ONBOARDING_STEP2 = "📜 *Adım 2/3* — Görevler nasıl çalışır\n\nBaşlık, zorluk ve son tarih belirle.\nSüre dolunca kanıt gönder.\nLonca oylar ve itibar + XP kazanırsın."
ONBOARDING_STEP3 = "🏆 *Adım 3/3* — Lonca ile büyü\n\n📊 İtibar → unvanlar açar\n✨ XP → seviye yükseltir\n🔥 Seri → her gün görev tamamla\n\n*Hazır mısın? «📜 Yeni Görev»e bas!*"

GROUP_WELCOME_BOT = "⚔️ *Lonca Ustası Anti-Doomer sizi selamlıyor.*\n\nBu grup artık lonca karargahı.\n\nKatılmak için bana mesaj gönderin 👉 @{bot_username}"
GROUP_NEW_MEMBER = "⚔️ *Yeni bir maceracı geldi.*\n\n*{hero_name}* yolculuğuna başlıyor.\n\n🎯 Ana hedef: _{main_goal}_"
GROUP_NEW_QUEST = "📜 *Yeni görev kabul edildi!*\n\n*{hero_name}* göreve başlıyor:\n*«{quest_title}»*\n\n⚔️ Zorluk: {difficulty}\n💰 Ödül: {points} itibar | {xp} XP\n⏳ Son tarih: {deadline}"
GROUP_QUEST_PENDING_REVIEW = "📋 *Görev lonca onayı bekliyor!*\n\n*{hero_name}* tamamladığını iddia ediyor:\n*«{quest_title}»*\n\nLonca üyeleri, lütfen oylarınızı kullanın:"
GROUP_QUEST_COMPLETED = "🏆 *Görev lonca tarafından onaylandı!*\n\n*{hero_name}* tamamladı:\n*«{quest_title}»*\n\n✨ İtibar: +{points} | XP: +{xp}\n🔥 Seri: {streak} gün\n📊 Seviye: {level} — _{level_name}_"
GROUP_QUEST_FAILED = "💔 *Görev tamamlanamadı...*\n\n*{hero_name}* bitiremedi:\n*«{quest_title}»*\n\nBu son değil — lonca seni destekliyor! 💪"
GROUP_QUEST_REJECTED = "❌ *Görev lonca tarafından reddedildi.*\n\n*{hero_name}*, pes etme — tekrar dene!"
GROUP_DAILY_CHECKIN = "☀️ *Günlük lonca yoklaması!*\n\nMaceracılar, bugün ne yapmayı planlıyorsunuz?\n\nBu mesajı yanıtlayın!"
GROUP_WEEKLY_REPORT = "📊 *«{guild_title}» loncası haftalık raporu*\n\n🏆 Haftanın kahramanı: *{hero_week}* ({points_week} puan)\n🔥 En iyi seri: *{streak_hero}* ({streak} gün)\n⚔️ En aktif: *{active_hero}* ({quests_count} görev)\n📜 Tamamlanan görev: {total_quests}"

ASK_QUEST_TITLE = "📜 *Yeni Görev*\n\nGörevin adı ne?\n\nVeya şablon seç:"
ASK_QUEST_DESC = "📝 Görevi açıkla — veya /skip yaz."
ASK_QUEST_DIFFICULTY = "⚔️ Zorluk seç:"
ASK_QUEST_DEADLINE = "⏳ Son tarih ne zaman?"
ASK_QUEST_DEADLINE_CUSTOM = "Tarihi manuel gir:\n`GG.AA.YYYY SS:DD`\n\nÖrnek: `25.12.2024 18:00`"
QUEST_TEMPLATES = ["📹 Video çek", "📚 Kitap oku", "🏋️ Spor salonuna git", "💻 Kod yaz", "📝 Makale yaz", "🎯 Diğer..."]
QUEST_CREATED = "✅ *Görev kabul edildi!*\n\n*«{quest_title}»*\n⚔️ {difficulty} | 💰 +{points} itibar | ✨ +{xp} XP\n⏳ Son tarih: {deadline}"
QUEST_DEADLINE_NOTIFICATION = "⏳ *Süre doldu.*\n\nGörev: *«{quest_title}»*\n\nMaceracı, sonucu bildir!"
QUEST_REMINDER_24H = "⏰ *Hatırlatma!*\n\n*«{quest_title}»* görevinin son tarihi *1 gün* kaldı.\n\nBaşarabilirsin! 💪"
QUEST_REMINDER_1H = "⚡ *Son bir saat!*\n\n*«{quest_title}»* görevi *1 saat* içinde bitiyor.\n\nHaydi! 🔥"
ASK_PROOF = "📸 Harika! Kanıtını gönder:\n— metin raporu\n— fotoğraf\n— belge/dosya"
QUEST_SENT_FOR_REVIEW = "📋 *Kanıt lonca incelemesine gönderildi!*\n\nÜyeler onaylayacak."
QUEST_COMPLETED_PRIVATE = "🏆 *Tebrikler, {hero_name}!*\n\n*«{quest_title}»* onaylandı!\n\n✨ +{points} itibar | +{xp} XP\n🔥 Seri: {streak} gün\n📊 Seviye: {level} — _{level_name}_"
QUEST_FAILED_PRIVATE = "💪 *Bu sefer olmadı.*\n\nHer başarısızlık seni daha güçlü yapar. Hazır mısın?"
QUEST_REJECTED_PRIVATE = "❌ *Görev lonca tarafından reddedildi.*\n\nVazgeçme — tekrar dene!"

# Ödül bildirimleri
REWARD_SINGLE_TITLE = "🎉 Yeni ödül!\n\n🏆 Unvan:\n{title_name}\n\nSeçmek için:\n/my_titles"
REWARD_SINGLE_CARD = "🎉 Yeni ödül!\n\n🛡 Yeni kart:\n{card_name}\n\nSeçmek için:\n/my_cards"
REWARD_MULTIPLE = "🎉 Yeni ödüller aldın!\n\n{items}\n\nEnvanteri aç:\n/my_titles\n/my_cards"
INVALID_DATE_FORMAT = "❌ Yanlış format. Dene: `GG.AA.YYYY SS:DD`"
DEADLINE_IN_PAST = "❌ Son tarih geçmişte olamaz."
NO_ACTIVE_QUESTS = "📭 *Aktif görev yok.*\n\nHemen başlamak için «📜 Yeni Görev»e bas!"

PROFILE_TEXT = "👤 *Maceracı Profili*\n\n🗡 Kahraman: *{hero_name}*\n🎯 Hedef: _{main_goal}_\n\n⭐ Seviye: {level} — _{level_name}_\n✨ XP: {xp}\n📊 İtibar: {reputation}\n🎖 Unvan: _{title}_\n\n🔥 Seri: {current_streak} gün (rekor: {best_streak})\n\n✅ Tamamlanan: {quests_done}\n❌ Başarısız: {quests_failed}\n\n{achievements_line}"
ACHIEVEMENTS_LINE = "🏅 *Başarımlar:* {achievements}"
NO_ACHIEVEMENTS = "🏅 *Henüz başarım yok* — görev tamamla!"

ACHIEVEMENT_UNLOCKED_PRIVATE = "🏅 *Yeni Başarım!*\n\n{icon} *{name}*\n_{description}_"
ACHIEVEMENT_UNLOCKED_GROUP = "🏅 *{hero_name}* başarım kazandı!\n\n{icon} *{name}*"

ACHIEVEMENTS_CATALOG = {
    "first_quest": {"icon": "⚔️", "name": "İlk Adım", "description": "İlk görevini tamamla"},
    "streak_3": {"icon": "🔥", "name": "Ateşli Seri", "description": "3 gün üst üste"},
    "streak_7": {"icon": "💫", "name": "Demir İrade", "description": "7 gün kesintisiz"},
    "streak_30": {"icon": "👑", "name": "Disiplin Efsanesi", "description": "30 gün üst üste"},
    "quests_5": {"icon": "🗡️", "name": "Deneyimli Maceracı", "description": "5 görev tamamladı"},
    "quests_10": {"icon": "🛡️", "name": "Lonca Gazisi", "description": "10 görev tamamladı"},
    "quests_25": {"icon": "🏆", "name": "Lonca Kahramanı", "description": "25 görev tamamladı"},
    "hard_quest": {"icon": "💎", "name": "Cesur", "description": "Zor görev tamamladı"},
    "hard_quests_5": {"icon": "🐉", "name": "Ejderha Avcısı", "description": "5 zor görev tamamladı"},
    "reputation_100": {"icon": "⭐", "name": "Yükselen Yıldız", "description": "100 itibar puanına ulaştı"},
}

LEADERBOARD_HEADER = "🏆 *«{guild_title}» Lonca Sıralaması*\n\n"
LEADERBOARD_ROW = "{rank}. {medal} *{hero_name}* — {reputation} puan | Sv.{level} _{title}_\n"
LEADERBOARD_EMPTY = "😔 Loncada henüz üye yok."
MEDALS = {1: "🥇", 2: "🥈", 3: "🥉"}

HISTORY_HEADER = "📖 *«{guild_title}» Lonca Tarihi*\n\n"
HISTORY_EMPTY = "📭 Loncada henüz etkinlik yok."
HISTORY_EVENT_TEMPLATES = {
    "new_member": "⚔️ *{hero_name}* loncaya katıldı",
    "new_quest": "📜 *{hero_name}* görevi aldı «{quest_title}»",
    "quest_completed": "🏆 *{hero_name}* tamamladı «{quest_title}»",
    "quest_failed": "💔 *{hero_name}* başaramadı «{quest_title}»",
    "quest_pending": "📋 *{hero_name}* incelemeye gönderdi «{quest_title}»",
    "quest_rejected": "❌ *{hero_name}* görevi reddedildi «{quest_title}»",
    "role_changed": "🛡 *{hero_name}* rolü değiştirildi",
    "team_quest": "⚔️ Takım görevi başladı «{quest_title}»",
    "achievement": "🏅 *{hero_name}* başarım kazandı",
}

ROLE_OWNER = "👑 Sahip"
ROLE_ADMIN = "🛡 Yönetici"
ROLE_MEMBER = "⚔️ Üye"
ROLE_LABELS = {"OWNER": ROLE_OWNER, "ADMIN": ROLE_ADMIN, "MEMBER": ROLE_MEMBER}
GUILD_REGISTERED = "⚔️ Lonca *{title}* kaydedildi! İlk sahibisiniz."
GUILD_ALREADY_EXISTS = "⚔️ Lonca *{title}* zaten kayıtlı!"
SELECT_ACTIVE_GUILD = "⚔️ Aktif loncayı seç:"
ACTIVE_GUILD_SET = "✅ Aktif lonca: *{title}*"

VOTE_CONFIRM = "✅ Onayla"
VOTE_REJECT = "❌ Reddet"
VOTE_OWN_QUEST = "⚠️ Kendi görevine oy veremezsin."
VOTE_ALREADY = "⚠️ Zaten oy verdin."
VOTE_REGISTERED = "✅ Oy kaydedildi!"

DONATE_MENU = "💎 *Anti-Doomer'ı Destekle*\n\nDestek yöntemini seç:"
DONATE_PREMIUM_INFO = "👑 *Premium Statüsü*\n\nİçerir:\n— Özel «👑 Koruyucu» unvanı\n— Sıralamada öncelik\n— Profilde özel rozet\n\nFiyat: *{price} ⭐ Telegram Stars*"
DONATE_COFFEE_INFO = "☕ *Yazarlara kahve ısmarla*\n\nBoş zamanımızda Anti-Doomer'ı geliştiriyoruz.\n\n💳 Kart numarası:\n`{card_number}`\n\nHer miktar büyük motivasyon. Teşekkürler! 🙏"
DONATE_THANKS = "🙏 *Teşekkürler, {hero_name}!*\n\nAnti-Doomer'ı destekledin.\nLonca bu cesareti unutmayacak!"
PREMIUM_ACTIVATED = "👑 *Premium aktif!*\n\nArtık *Lonca Koruyucusu* oldun.\nProfiline özel rozet eklendi."

HELP_TEXT = "📖 *Maceracı El Kitabı*\n\n*Komutlar:*\n/start — kayıt\n/help — bu yardım\n/cancel — mevcut işlemi iptal et\n\n*Menü:*\n📜 *Yeni Görev* — görev oluştur\n🗡 *Görevlerim* — aktif görevler\n🏆 *Liderler* — lonca sıralaması\n📖 *Tarih* — lonca olayları\n👤 *Profil* — istatistiklerin\n⚔️ *Lonca Değiştir*\n💎 *Destek* — bağış ve premium\n\n*Zorluklar:*\n🟢 Kolay = +10 itibar, +15 XP\n🟡 Orta = +20 itibar, +35 XP\n🔴 Zor = +40 itibar, +70 XP"

REACTION_FIRE = "🔥 Destekle"
REACTION_MUSCLE = "💪 Motive et"
REACTION_LAUGH = "😂 Şakala"
NOT_REGISTERED = "👋 Henüz kayıt olmadın.\n\n/start yaz"
NOT_IN_GUILD = "🏰 Henüz herhangi bir loncada değilsin.\n\nBaşlamak için:\n1. Botu bir gruba ekle.\n2. Grupta /join yaz.\n3. Buraya dön."
JOIN_GUILD_INSTRUCTIONS = "🏰 Henüz herhangi bir loncada değilsin.\n\nBaşlamak için:\n1. Botu bir gruba ekle.\n2. Grupta /join yaz.\n3. Buraya dön."
JOIN_GUILD_BUTTON = "🏰 Loncaya katıl"
OPEN_PROFILE_BUTTON = "👤 Profili aç"
WELCOME_TO_GUILD_MESSAGE = "🎉 Loncaya hoş geldin!\n\nArtık şunları yapabilirsin:\n• görevler oluştur;\n• görevleri tamamla;\n• başarılar kazan;\n• lonca hayatına katıl."
ERROR_GENERIC = "⚠️ Bir şeyler ters gitti. Tekrar dene."

DONATE_PERSONAL_PREMIUM_INFO = "👑 *Kişisel Premium*\n\nSonsuza kadar:\n— Sıralamada 👑 rozeti\n— «Koruyucu» unvanı\n— Lonca tarihinde öncelik\n\nFiyat: *{price} ⭐ Telegram Stars*"
DONATE_GUILD_PREMIUM_INFO = "🏰 *Lonca Premiumu*\n\n*Tüm lonca* için {days} gün:\n— Özel GIF paketleri\n— /upload_gif ile kendi GIF'lerini yükle\n— Genişletilmiş lonca istatistikleri\n— Lonca adında 🏰 rozeti\n\nFiyat: *{price} ⭐ Telegram Stars*\n_(Sadece lonca sahibi için)_"
DONATE_COFFEE_INFO = "☕ *Yazarlara kahve ısmarla*\n\nBoş zamanımızda Anti-Doomer'ı geliştiriyoruz.\n\nMiktar seç:"
PERSONAL_PREMIUM_ACTIVATED = "👑 *Kişisel Premium aktif!*\n\nArtık *Lonca Koruyucusu* oldun.\n👑 rozeti adına eklendi."
GUILD_PREMIUM_ACTIVATED = "🏰 *Lonca Premiumu aktif!*\n\n*«{guild_title}»* loncası *{until}* tarihine kadar Premium.\n\nÖzel GIF yüklemek için /upload_gif success veya /upload_gif fail"
GUILD_PREMIUM_ANNOUNCED = "🏰 *Lonca Premium statüsü aldı!*\n\n*{hero_name}* *«{guild_title}»* loncasını destekledi.\n\nPremium *{until}* tarihine kadar aktif. Özel GIF'ler geliyor! 🎉"
GUILD_MEMBERS_HEADER = "⚔️ *«{guild_title}» Lonca Üyeleri*\n\n"
GUILD_MEMBERS_EMPTY = "😔 Loncada henüz üye yok."
GUILD_MEMBER_ROW = "{role_icon} *{hero_name}* — {title} | {reputation} puan\n"
ROLE_ICONS = {"OWNER": "👑", "ADMIN": "🛡", "MEMBER": "⚔️"}
