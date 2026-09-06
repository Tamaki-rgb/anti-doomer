"""
Текст интерфейса. Баланс игры (пороги XP/репутации/наград) — в
app/domain/balance.py, здесь только локализованные названия и строки.
"""
from app.bot.locales import common

DIFFICULTY_LABELS = {'easy': '🟢 Kolay', 'medium': '🟡 Orta', 'hard': '🔴 Zor'}

LEVEL_NAMES = {
    1: 'Acemi', 2: 'Maceracı', 3: 'İzci', 4: 'Avcı', 5: 'Efsane',
    6: 'Gazi', 7: 'Disiplin Ustası', 8: 'Düzen Kahramanı', 9: 'İrade Gezgini',
    10: 'Üretkenlik Şövalyesi', 11: 'Zaman Bekçisi', 12: 'Stratejist', 13: 'Savaş Lordu',
    14: 'İrade Arkonu', 15: 'Disiplin Titanı', 16: 'Alışkanlıklar Efendisi', 17: 'Yüce Muhafız',
    18: 'Yıkılmaz', 19: 'Odak Baş Büyücüsü', 20: 'Efsanevi Kahraman', 21: 'Mitik Gezgin',
    22: 'Ölümsüz', 23: 'Zaman Efendisi', 24: 'Disiplin Avatarı', 25: 'Kader Şekillendiricisi',
    26: 'Sonsuzluk Bekçisi', 27: 'Düzen Demiurgosu', 28: 'Mutlak İrade', 29: 'Efsane Varlığı',
    30: 'Anti-Doomer Efendisi',
}
REPUTATION_TITLE_NAMES = [
    'Acemi', 'Maceracı', 'İzci', 'Erteleme Avcısı', 'Lonca Efsanesi',
    'Onur Bekçisi', 'Topluluğun Direği', 'Güven Sembolü', 'Yaşayan Efsane',
    'Loncanın İkonu', 'Halkın Sesi',
]


def get_title(reputation: int) -> str:
    return common.get_title(REPUTATION_TITLE_NAMES, reputation)


def get_level_name(level: int) -> str:
    return common.get_level_name(LEVEL_NAMES, level)


CHOOSE_LANGUAGE = "🌍 Dil seçin:"
LANGUAGE_SET = "✅ Dil ayarlandı: Türkçe"

WELCOME_PRIVATE = "⚔️ *Merhaba, yabancı.*\n\nBen Lonca Ustası Anti-Doomer.\n\nTören başlıyor. Kahramanının adı ne?\n_(Bir karakter adı oluştur)_"
FREE_TEXT_INVALID = "🚫 Bu geçerli değil (boş ya da yalnızca özel karakterler). Tekrar dene."
ASK_MOTIVATION = "📜 *Ad kaydedildi.*\n\nNeden ertelemeyi yenmek istiyorsun?"
ASK_GOAL = "🔥 *Sözler kabul edildi.*\n\n*Ana hedefini* söyle.\n\n_(Somut ol: «100 Shorts yayınla»)_"
REGISTRATION_DONE = "✅ *Tören tamamlandı!*\n\nHoş geldin, *{hero_name}*!\n\n🎯 Hedefin: _{main_goal}_\n\nŞimdi loncanı seç."
NO_GUILDS_AVAILABLE = "🏰 *Loncanda ilk sen olabilirsin!*\n\nLonca demek, alışkanlıkların sadece sen ve bot arasında kalmaz — arkadaşların da görür, ve seni gerçekten takip eden biri varken bir seriyi sürdürmek çok daha kolay olur.\n\nBotu grubuna ekle — biri orada /join yazar yazmaz lonca kendiliğinden oluşur.\n\nŞimdi hazır değil misin? Sorun değil, tek başına başla — loncayı istediğin zaman menüden bağlayabilirsin."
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
GROUP_QUEST_REJECTED = "❌ *Görev lonca tarafından reddedildi.*\n\n*{hero_name}*, *«{quest_title}»* incelemeyi geçemedi. Pes etme — tekrar dene!"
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
ASK_PROOF = "📸 Harika! Kanıtını gönder:\n— metin raporu\n— fotoğraf (10 MB'a kadar)\n— video (50 MB'a kadar)\n— belge/dosya (20 MB'a kadar)"
QUEST_SENT_FOR_REVIEW = "📋 *Kanıt lonca incelemesine gönderildi!*\n\nÜyeler onaylayacak."
QUEST_COMPLETED_PRIVATE = "🏆 *Tebrikler, {hero_name}!*\n\n*«{quest_title}»* onaylandı!\n\n✨ +{points} itibar | +{xp} XP\n🔥 Seri: {streak} gün\n📊 Seviye: {level} — _{level_name}_"
QUEST_FAILED_PRIVATE = "💪 *Bu sefer olmadı.*\n\nHer başarısızlık seni daha güçlü yapar. Hazır mısın?"
QUEST_REJECTED_PRIVATE = "❌ *Görev lonca tarafından reddedildi.*\n\nVazgeçme — tekrar dene!"

# Ödül bildirimleri
REWARD_SINGLE_TITLE = "🎉 Yeni ödül!\n\n🏆 Unvan:\n{title_name}{description_line}\n\nSeçmek için:\n/my_titles"
REWARD_SINGLE_CARD = "🎉 Yeni ödül!\n\n🛡 Yeni kart:\n{card_name}{description_line}\n\nSeçmek için:\n/my_cards"
REWARD_MULTIPLE = "🎉 Yeni ödüller aldın!\n\n{items}\n\nEnvanteri aç:\n/my_titles\n/my_cards"
INVALID_DATE_FORMAT = "❌ Yanlış format. Dene: `GG.AA.YYYY SS:DD`"
DEADLINE_IN_PAST = "❌ Son tarih geçmişte olamaz."
NO_ACTIVE_QUESTS = "📭 *Aktif görev yok.*\n\nHemen başlamak için «📜 Yeni Görev»e bas!"

PROFILE_TEXT = "👤 *Maceracı Profili*\n\n🗡 Kahraman: *{hero_name}*\n🎯 Hedef: _{main_goal}_{extra_lines}\n\n⭐ Seviye: {level} — _{level_name}_\n✨ XP: {xp}\n📊 İtibar: {reputation}\n🎖 Unvan: _{title}_\n\n🔥 Seri: {current_streak} gün (rekor: {best_streak})\n\n✅ Tamamlanan: {quests_done}\n❌ Başarısız: {quests_failed}\n📅 Üyelik: {reg_date}\n\n{achievements_line}"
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

LEADERBOARD_MENU_HEADER = "🏆 *Sıralama*\n"
LEADERBOARD_MENU_BTN = "🏆 Sıralama"
LEADERBOARD_YOUR_GUILD_RANK = "📍 «{guild_title}» loncasındaki sıran: *#{rank}* / {total}\n"
LEADERBOARD_NOT_IN_GUILD = "📍 Henüz bir loncaya üye değilsin.\n"
LEADERBOARD_XP_BTN = "🌍 XP'ye göre Top-10"
LEADERBOARD_REP_BTN = "🌍 İtibara göre Top-10"
LEADERBOARD_BACK_BTN = "◀️ Geri"
GLOBAL_LEADERBOARD_XP_HEADER = "🌍 *Küresel Top-10 — XP'ye göre*\n\n"
GLOBAL_LEADERBOARD_REP_HEADER = "🌍 *Küresel Top-10 — itibara göre*\n\n"
GLOBAL_LEADERBOARD_XP_ROW = "{rank}. {medal} *{hero_name}* ({guild_name}) — {xp} XP | Sv.{level}\n"
GLOBAL_LEADERBOARD_REP_ROW = "{rank}. {medal} *{hero_name}* ({guild_name}) — {reputation} itibar | _{title}_\n"
GLOBAL_LEADERBOARD_NO_GUILD = "loncasız"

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
    "commitment_done": "📿 *{hero_name}* yükümlülüğünü yerine getirdi «{quest_title}»",
    "commitment_missed": "📿 *{hero_name}* yükümlülüğünü kaçırdı «{quest_title}»",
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

DONATE_MENU = (
    "💎 *Anti-Doomer'ı Destekle*\n\n"
    "*👤 Personal Premium* — {personal_price}⭐ / {personal_days} gün:\n"
    "▸ Profil ve lider tablosunda adının yanında özel emoji\n"
    "▸ Profilinde kişisel not (moto)\n"
    "▸ Koleksiyonunda özel \"Premium\" kartı\n\n"
    "*🏰 Guild Premium* — {guild_price}⭐ / {guild_days} gün (tüm lonca için):\n"
    "▸ Başarı/başarısızlık/destek/seri kutlaması için loncaya özel GIF'ler — ortak değil, kendi\n"
    "▸ Lider tablosunda ve lonca kartında 🏰 rozeti\n\n"
    "*☕ Sadece destek ol* — herhangi bir miktar, ayrıcalık yok, sadece gönülden.\n\n"
    "Destek yöntemini seç:"
)
DONATE_THANKS = "🙏 *Teşekkürler, {hero_name}!*\n\nAnti-Doomer'ı destekledin.\nLonca bu cesareti unutmayacak!"

HELP_TEXT = "📖 *Maceracı El Kitabı*\n\n*Komutlar:*\n/start — kayıt\n/help — bu yardım\n/cancel — mevcut işlemi iptal et\n\n*Menü:*\n🗡 *Görevlerim* — aktif görevler + yeni oluştur\n📿 *Yükümlülükler* — günlük yükümlülükler (görev değil — yaşam tarzı)\n🏰 *Lonca* — sıralama, geçmiş, lonca değiştir\n👤 *Profil* — istatistikler, ayarlar, evcil hayvanlar ve ekipman\n💎 *Destek* — bağış ve premium\n\n*Zorluklar:*\n🟢 Kolay = +10 itibar, +15 XP\n🟡 Orta = +20 itibar, +35 XP\n🔴 Zor = +40 itibar, +70 XP"

REACTION_FIRE = "🔥 Destekle"
REACTION_MUSCLE = "💪 Motive et"
REACTION_LAUGH = "😂 Şakala"
NOT_REGISTERED = "👋 Henüz kayıt olmadın.\n\n/start yaz"
NOT_IN_GUILD = "🏰 Henüz herhangi bir loncada değilsin.\n\nBaşlamak için:\n1. Botu bir gruba ekle.\n2. Grupta /join yaz.\n3. Buraya dön."
JOIN_GUILD_INSTRUCTIONS = "🏰 Henüz herhangi bir loncada değilsin.\n\nBaşlamak için:\n1. Botu bir gruba ekle.\n2. Grupta /join yaz.\n3. Buraya dön."
JOIN_GUILD_BUTTON = "🏰 Loncaya katıl"
JOIN_GUILD_ADD_BOT_BUTTON = "➕ Botu bir gruba ekle"
OPEN_PROFILE_BUTTON = "👤 Profili aç"
WELCOME_TO_GUILD_MESSAGE = "🎉 Loncaya hoş geldin!\n\nArtık şunları yapabilirsin:\n• görevler oluştur;\n• görevleri tamamla;\n• başarılar kazan;\n• lonca hayatına katıl."
ERROR_GENERIC = "⚠️ Bir şeyler ters gitti. Tekrar dene."

DONATE_PERSONAL_PREMIUM_INFO = "👑 *Kişisel Premium*\n\n{days} gün boyunca:\n— Sıralamada 👑 rozeti\n— «Koruyucu» unvanı\n— Lonca tarihinde öncelik\n\nFiyat: *{price} ⭐ Telegram Stars*"
DONATE_GUILD_PREMIUM_INFO = "🏰 *Lonca Premiumu*\n\n*Tüm lonca* için {days} gün:\n— Özel GIF paketleri\n— /upload_gif ile kendi GIF'lerini yükle\n— Genişletilmiş lonca istatistikleri\n— Lonca adında 🏰 rozeti\n\nFiyat: *{price} ⭐ Telegram Stars*\n_(Sadece lonca sahibi için)_"
DONATE_COFFEE_INFO = "☕ *Yazarlara kahve ısmarla*\n\nBoş zamanımızda Anti-Doomer'ı geliştiriyoruz.\n\nMiktar seç:"
PERSONAL_PREMIUM_ACTIVATED = "👑 *Kişisel Premium {until} tarihine kadar aktif!*\n\nArtık *Lonca Koruyucusu* oldun.\n👑 rozeti adına eklendi.\n\nProfilini özelleştir:\n`/set_emoji` — 👑 yerine kendi rozetin\n`/set_note metin` — profilinde kişisel not"
PERSONAL_PREMIUM_EXPIRING_SOON = "⏳ *Kişisel Premium'un yakında bitiyor!*\n\n*{until}* tarihine kadar aktif.\n«💎 Destek Ol» menüsünden uzat."
PERSONAL_PREMIUM_EXPIRING_IN_DAYS = "⏳ *Kişisel Premium'un {days} gün içinde sona eriyor!*\n\n*{until}* tarihine kadar aktif.\n«💎 Destek Ol» menüsünden uzat."
GUILD_PREMIUM_EXPIRING_IN_DAYS = "⏳ *«{guild_title}» loncasının Premium'u {days} gün içinde sona eriyor!*\n\n*{until}* tarihine kadar aktif.\nGIF'lerini kaybetmemek için «💎 Destek Ol» menüsünden uzat."
GUILD_PREMIUM_EXPIRED = "🏰 *«{guild_title}» loncasının Premium'u sona erdi.*\n\nKendi GIF'leriniz şimdilik gizli (ortak olanlar kullanılıyor). «💎 Destek Ol» menüsünden Premium'u uzatın — GIF'leriniz otomatik olarak geri gelecek."
PERSONAL_PREMIUM_EXPIRED = "👑 *Kişisel Premium'un sona erdi.*\n\nEmoji ve notunu geri almak için «💎 Destek Ol» menüsünden uzat."
GUILD_PREMIUM_ACTIVATED = "🏰 *Lonca Premiumu aktif!*\n\n*«{guild_title}»* loncası *{until}* tarihine kadar Premium.\n\nÖzel GIF yüklemek için /upload_gif success veya /upload_gif fail"
GUILD_PREMIUM_ANNOUNCED = "🏰 *Lonca Premium statüsü aldı!*\n\n*{hero_name}* *«{guild_title}»* loncasını destekledi.\n\nPremium *{until}* tarihine kadar aktif. Özel GIF'ler geliyor! 🎉"
GUILD_MEMBERS_HEADER = "⚔️ *«{guild_title}» Lonca Üyeleri*\n\n"
GUILD_MEMBERS_EMPTY = "😔 Loncada henüz üye yok."
GUILD_MEMBER_ROW = "{role_icon} *{hero_name}* — {title} | {reputation} puan\n"
ROLE_ICONS = {"OWNER": "👑", "ADMIN": "🛡", "MEMBER": "⚔️"}

PROOF_TOO_LARGE = "❌ Dosya çok büyük ({kind} için limit: {limit_mb} MB).\n\nDaha küçük bir dosya veya metin raporu gönder."
PROOF_KIND_PHOTO = "fotoğraflar"
PROOF_KIND_VIDEO = "videolar"
PROOF_KIND_DOCUMENT = "belgeler"

# ── Ana menü butonları (Reply klavye) ────────────────────────────
MENU_NEW_QUEST     = "📜 Yeni Görev"
MENU_MY_QUESTS     = "🗡 Görevlerim"
MENU_LEADERBOARD   = "🏆 Liderler"
MENU_HISTORY       = "📖 Lonca Geçmişi"
MENU_PROFILE       = "👤 Profil"
MENU_STATS         = "📈 İstatistikler"
MENU_SUPPORT       = "💎 Destek Ol"
MENU_HELP          = "❓ Yardım"
MENU_LEADERBOARD   = "🏆 Sıralama"
MENU_SWITCH_GUILD  = "⚔️ Lonca Değiştir"
MENU_SETTINGS      = "⚙️ Ayarlar"
MENU_GUILD         = "🏰 Lonca"
PROFILE_SETTINGS_BTN = "⚙️ Ayarlar"
PROFILE_STATS_BTN = "📈 İstatistikler"
PROFILE_PETS_BTN = "🐾 Evcil Hayvanlar ve Ekipman"
PROFILE_REFERRALS_BTN = "👥 Referanslar"
REFERRAL_INFO_HEADER = "👥 *Referansların*\n\nBağlantın: {link}\n\nOnaylanan: *{confirmed}* / {total} davet edilen\n_(onaylı = en az 1 görevi tamamladı)_\n"
REFERRAL_CONFIRMED_MARK = "✅"
REFERRAL_PENDING_MARK = "⏳"
REFERRAL_ROW = "{status} {hero_name}\n"
PETS_COMING_SOON = "🐾 *Evcil Hayvanlar ve Ekipman*\n\nBu bölüm yakında geliyor. Altyapı hazır — sadece içerik ekleniyor."
GUILD_HISTORY_BTN = "📖 Geçmiş"
GUILD_SWITCH_BTN = "🔄 Lonca değiştir"

# ── Kayıt: ek mesajlar ────────────────────────────────────────────
ALREADY_REGISTERED   = "⚔️ Zaten kayıtlısın, *{hero_name}*!\n\nAşağıdaki menüyü kullan."
REGISTRATION_ERROR   = "⚠️ Kayıt hatası. Tekrar /start dene.\n\n_{error}_"
JOIN_GUILD_ERROR     = "⚠️ Katılma hatası. Tekrar /start dene.\n\n_{error}_"
REGISTRATION_CANCELLED = "Kayıt iptal edildi. /start yaz"

# ── Ayarlar ─────────────────────────────────────────────────
SETTINGS_BTN_NAME     = "✏️ Kahraman adını değiştir"
SETTINGS_BTN_GOAL      = "🎯 Ana hedefi değiştir"
SETTINGS_BTN_LANG      = "🌍 Dili değiştir"
SETTINGS_BTN_CLOSE     = "❌ Kapat"
SETTINGS_MENU_TEXT     = "⚙️ *Ayarlar*\n\n🗡 Kahraman: *{hero_name}*\n🎯 Hedef: _{main_goal}_\n🌍 Dil: {lang_label}\n\nNeyi değiştirmek istersin?"
SETTINGS_CLOSED        = "✅ Ayarlar kapatıldı."
SETTINGS_ASK_NAME      = "✏️ *Yeni kahraman adını gir:*\n_(veya /cancel)_"
SETTINGS_ASK_GOAL      = "🎯 *Yeni ana hedefi gir:*\n_(veya /cancel)_"
SETTINGS_ASK_LANG      = "🌍 *Bir dil seç:*"
SETTINGS_BACK          = "← Geri"
SETTINGS_NAME_TOO_LONG = "❌ En fazla 100 karakter."
SETTINGS_GOAL_TOO_LONG = "❌ En fazla 500 karakter."
SETTINGS_NAME_CHANGED  = "✅ İsim değişti:\n*{old_name}* → *{new_name}*"
SETTINGS_GOAL_CHANGED  = "✅ Hedef güncellendi:\n🎯 _{new_goal}_"
SETTINGS_LANG_CHANGED  = "✅ Dil değişti: {lang_label}"
SETTINGS_CANCELLED     = "❌ Değişiklikler iptal edildi."

PROFILE_ROLE_WORD = "Rol"
PROFILE_TITLE_WORD = "Unvan"
PROFILE_PATRON_LABEL = "Maceracıların Koruyucusu"

# ── İstatistikler ────────────────────────────────────────────
STATS_TEXT = "📈 *İstatistiklerim*\n\n🗡 Kahraman: *{hero_name}*\n📅 Üyelik: {reg_date}\n\n⭐ Seviye: {level} — _{level_name}_\n{xp_line}\n📊 İtibar: {reputation}{next_title_line}\n\n🔥 Güncel seri: {current_streak} gün\n🏆 En iyi seri: {best_streak} gün\n\n✅ Tamamlanan: {quests_done}\n❌ Başarısız: {quests_failed}\n📈 Başarı oranı: *{rate}%*"
STATS_XP_LEFT      = "✨ XP: {xp} ({next_level}. seviyeye: {xp_left} XP kaldı)"
STATS_XP_MAX       = "✨ XP: {xp} (maksimum seviye!)"
STATS_NEXT_TITLE   = "\n🎖 «{title}»'a: {rep_left} puan kaldı"

# ── Lonca geçmişi / üyeleri ───────────────────────────────────────
HISTORY_HEADER       = "📖 *Lonca Geçmişi «{guild_title}»*\n\n"
HISTORY_MEMBERS_WORD = "👥 *Üyeler:*\n"
HISTORY_OWNER_LINE   = "  👑 {owner_name} — {owner_label}\n"
HISTORY_ADMIN_LINE   = "  🛡 {admin_name} — {admin_label}\n"
HISTORY_MEMBER_COUNT = "  ⚔️ Üyeler: {count}\n\n"
LABEL_OWNER          = "Sahip"
LABEL_ADMIN          = "Yönetici"
NO_OWNER_PLACEHOLDER = "—"
MEMBERS_HEADER       = "⚔️ *Lonca Üyeleri «{guild_title}»*\n\n"

# ── guild_manage.py: управление гильдией ────────────────────────
GM_STATS_FORBIDDEN = "🛡 İstatistikleri yalnızca sahip ve yöneticiler görebilir."
GM_ONLY_OWNER_PROMOTE = "👑 Yöneticileri yalnızca sahip atayabilir."
GM_ONLY_OWNER_ROLES = "👑 Rolleri yalnızca sahip değiştirebilir."
GM_PROMOTE_USAGE = "Kullanım: `/promote Kahraman_Adı`"
GM_DEMOTE_USAGE = "Kullanım: `/demote Kahraman_Adı`"
GM_HERO_NOT_FOUND_IN_GUILD = "❌ *{hero_name}* kahramanı loncada bulunamadı."
GM_HERO_NOT_FOUND = "❌ *{hero_name}* kahramanı bulunamadı."
GM_CANNOT_CHANGE_OWNER = "❌ Sahibin rolü değiştirilemez."
GM_CANNOT_DEMOTE = "❌ Yalnızca bir Yöneticiyi indirebilirsin."
GM_PROMOTED = "🛡 *{hero_name}* artık Lonca Yöneticisi!"
GM_DEMOTED = "⚔️ *{hero_name}* artık Lonca Üyesi."
GM_GUILD_INFO_TEXT = "🏰 *«{guild_title}» Loncası*{premium_line}\n\n👑 Sahip: *{owner_name}*\n👥 Üyeler: *{member_count}*\n📜 Toplam tamamlanan görev: *{total_quests}*\n📅 Kuruluş: {created_at}\n\n🏆 *İlk 3:*\n{top3_text}"
GM_GUILD_PREMIUM_LINE = "\n🏰 *Premium* {until} tarihine kadar"
GM_TOP3_ROW = "  {medal} {hero_name} — {reputation} puan\n"
GM_TOP3_EMPTY = "  Henüz veri yok"
GM_STATS_TEXT = "📊 *«{guild_title}» Lonca İstatistikleri*\n_(son 7 gün)_\n\n👥 Üyeler: *{member_count}*\n✅ Tamamlanan görevler: *{completed_week}*\n❌ Başarısız görevler: *{failed_week}*\n🔥 Ortalama seri: *{avg_streak} gün*\n\n😴 *3+ gündür pasif:*\n{inactive_names}"
GM_ALL_ACTIVE = "Herkes aktif 🎉"
GM_UPLOAD_PREMIUM_REQUIRED = "🏰 *Özel GIF'ler yalnızca Lonca Premium ile kullanılabilir.*\n\nDetaylar için «{support_btn}» butonuna dokun."
GM_UPLOAD_USAGE = "Kullanım:\n`/upload_gif success` — başarı GIF'leri\n`/upload_gif fail` — başarısızlık GIF'leri\n`/upload_gif support` — destek GIF'leri"
GM_UPLOAD_TYPE_SUCCESS = "🏆 başarı"
GM_UPLOAD_TYPE_FAIL = "💔 başarısızlık"
GM_UPLOAD_TYPE_SUPPORT = "💪 destek"
GM_UPLOAD_TYPE_CELEBRATION = "🎉 kutlama (üst üste her 5 zaferde)"
GM_UPLOAD_PROMPT = "📤 *{label} GIF yükleniyor*\n\nŞu an yüklü: *{count}/{max}*\n\nHerhangi bir Telegram animasyonu gönder — önizleme gösterip onay isteyeceğim.\nYa da iptal için /cancel yaz."
GM_UPLOAD_NOT_ANIMATION = "❌ Bu bir Telegram animasyonu değil. GIF, dahili animasyon veya kısa bir mp4 gönder."
GM_UPLOAD_CONFIRM_CAPTION = "📎 *{file_name}*\n\nBu GIF lonca medya kitaplığına eklensin mi?"
GM_UPLOAD_BTN_ADD = "✅ Kitaplığa ekle"
GM_UPLOAD_BTN_CANCEL = "❌ İptal"
GM_UPLOAD_CANCELLED = "❌ Yükleme iptal edildi."
GM_UPLOAD_LIMIT_REACHED = "❌ Limit doldu — tür başına en fazla {max} GIF."
GM_UPLOAD_ADDED = "✅ *{file_name}* lonca medya kitaplığına eklendi!"
GM_MYGIFS_FORBIDDEN = "🛡 Medya kitaplığı yalnızca sahip ve yöneticiler için kullanılabilir."
GM_MYGIFS_PREMIUM_REQUIRED = "🏰 Medya kitaplığı yalnızca Lonca Premium ile kullanılabilir."
GM_MYGIFS_HEADER = "🎬 *«{guild_title}» Lonca Medya Kitaplığı*\n\n"
GM_MYGIFS_DELETE_HINT = "\nSilmek için: `/delete_gif <id>`"
GM_DELETE_FORBIDDEN = "🛡 GIF'leri yalnızca sahip ve yöneticiler silebilir."
GM_DELETE_USAGE = "Kullanım: `/delete_gif <id>`\n\nID'yi `/my_gifs` içinde gör"
GM_DELETE_DONE = "✅ GIF silindi."
GM_DELETE_NOT_FOUND = "❌ GIF bulunamadı. ID'yi `/my_gifs` üzerinden kontrol et"

# ── guild.py: регистрация/вступление в группе ────────────────────
GUILD_CMD_GROUP_ONLY = "Bu komut bir grupta kullanılmalıdır."
JOIN_CMD_GROUP_ONLY = "Bu komut lonca grubunda kullanılmalıdır."
GUILD_NOT_REGISTERED_YET = "⚔️ Bu grup henüz kayıtlı değil.\n/register_guild yaz"
JOIN_NEED_PRIVATE_REGISTER = "⚔️ Önce botla özel sohbette kaydol!\n@{bot_username} aç ve /start yaz"
JOIN_ALREADY_MEMBER = "⚔️ *{hero_name}*, zaten «{guild_title}» loncasındasın!\nAktif lonca güncellendi ✅"
JOIN_SUCCESS_GROUP = "⚔️ *{hero_name}* «{guild_title}» loncasına katıldı! ✅"

# ── inventory.py: титулы/карточки/emoji/заметка ──────────────────
INV_NOT_REGISTERED_SHORT = "Kayıt olmak için /start yaz."
INV_TITLES_EMPTY = "🎖 *Unvan koleksiyonun boş.*\n\nUnvanlar lonca etkinlik ve yarışmalarına katılım için verilir."
INV_MY_TITLES_HEADER = "🎖 *Unvanların:*\n\n"
INV_SELECT_BTN = "«{name}» seç"
INV_TITLE_SET = "✅ Aktif unvan: *«{name}»*"
INV_TITLE_NOT_FOUND = "❌ Unvan bulunamadı."
INV_CARDS_EMPTY = "🎴 *Kart koleksiyonun boş.*\n\nKartlar lonca etkinliklerine katılım için verilir."
INV_MY_CARDS_HEADER = "🎴 *Kartların:*\n\n"
INV_CARD_SET = "✅ Aktif kart: *«{name}»*"
INV_CARD_NOT_FOUND = "❌ Kart bulunamadı."
INV_EMOJI_PREMIUM_REQUIRED = "👑 Özel emoji yalnızca *Kişisel Premium* ile kullanılabilir.\n\nDetaylar için «{support_btn}» butonuna dokun."
INV_EMOJI_PROMPT = "⚔️ *Özel emojini seç:*\n\nProfilinde ve liderlik tablosunda adının yanında görünecek."
INV_EMOJI_INVALID = "❌ Geçersiz emoji."
INV_EMOJI_SET = "✅ Özel emojin: *{emoji}*"
INV_NOTE_PREMIUM_REQUIRED = "👑 Kişisel not yalnızca *Kişisel Premium* ile kullanılabilir."
INV_NOTE_EMPTY_ERROR = "❌ Not boş olamaz.\nKomuttan sonra bir şey yaz, örneğin:\n`/set_note Sloganın burada`"
INV_NOTE_SAVED = "✅ Kişisel not kaydedildi:\n_{note}_"
INV_NOTE_TRUNCATED = "✂️ Notun 60 karakterden uzundu — sığacak şekilde kısalttım."
INV_NOTE_PROMPT = "📝 Notunu komuttan sonra yaz:\n`/set_note Sloganın burada` (60 karaktere kadar)"

# ── donate.py: остальные строки ───────────────────────────────
DONATE_PERSONAL_ACTIVE_UNTIL = "👑 Kişisel Premium — {until} tarihine kadar aktif ✅"
DONATE_PERSONAL_ACTIVE = "👑 Kişisel Premium — aktif ✅"
DONATE_PERSONAL_BTN = "👑 Kişisel Premium — {price} ⭐ / {days} gün"
DONATE_PERSONAL_EXTEND_BTN = "👑 Kişisel Premium'u uzat (+{days} gün) — {price} ⭐"
DONATE_GUILD_EXTEND_BTN = "🏰 Lonca Premium'u uzat (+{days} gün) — {price} ⭐"
DONATE_GUILD_ACTIVE_UNTIL_BTN = "✅ Lonca Premium {until} tarihine kadar aktif"
DONATE_GUILD_BTN = "🏰 Lonca Premium — {price} ⭐ / {days} gün"
DONATE_COFFEE_BTN = "☕ Yazarlara kahve ısmarla"
DONATE_PAY_STARS_BTN = "⭐ {price} Stars öde"
DONATE_BACK_BTN = "← Geri"
DONATE_PERSONAL_ACTIVE_ALERT = "👑 Kişisel Premium'un {until} tarihine kadar aktif!"
DONATE_PERSONAL_ACTIVE_ALERT_NO_DATE = "👑 Kişisel Premium'un zaten aktif!"
DONATE_GUILD_ACTIVE_ALERT = "🏰 Lonca Premium {until} tarihine kadar aktif"
DONATE_GUILD_OWNER_ONLY = "🏰 Guild Premium'ı sadece lonca sahibi satın alabilir."
DONATE_COFFEE_15 = "☕ 15 ⭐"
DONATE_COFFEE_30 = "☕ 30 ⭐"
DONATE_COFFEE_50 = "☕ 50 ⭐"
DONATE_INVOICE_PERSONAL_TITLE = "👑 Kişisel Premium — Anti-Doomer"
DONATE_INVOICE_PERSONAL_DESC = "{days} gün boyunca Maceracıların Koruyucusu: emoji, not, rozet"
DONATE_INVOICE_PERSONAL_LABEL = "Kişisel Premium"
DONATE_INVOICE_GUILD_TITLE = "🏰 Lonca Premium — Anti-Doomer"
DONATE_INVOICE_GUILD_DESC = "{days} gün boyunca tüm lonca için özel GIF'ler ve ayrıcalıklar"
DONATE_INVOICE_GUILD_LABEL = "Lonca Premium"
DONATE_INVOICE_COFFEE_TITLE = "☕ Yazarlar için kahve — Anti-Doomer"
DONATE_INVOICE_COFFEE_DESC = "Proje yazarlarına destek"
DONATE_INVOICE_COFFEE_LABEL = "Kahve"
DONATE_CARD_ADDED_CAPTION = "🎴 *«{card_name}» kartı koleksiyonuna eklendi!*\n\nAktif et: /my_cards"

# ── quest.py: оставшиеся строки ───────────────────────────────
BTN_CANCEL = "❌ İptal"
DEADLINE_IN_HOURS_0 = "0 saat sonra"
DEADLINE_IN_HOURS = "{hours} saat sonra"
DEADLINE_IN_DAYS = "{days} gün sonra"
QUEST_CREATION_CANCELLED = "❌ Görev oluşturma iptal edildi."
ACTION_CANCELLED = "❌ İşlem iptal edildi."
ASK_QUEST_TITLE_PLAIN = "📜 Görev başlığını gir:"
DIFF_EASY_BTN = "🟢 Kolay (+10)"
DIFF_MEDIUM_BTN = "🟡 Orta (+20)"
DIFF_HARD_BTN = "🔴 Zor (+40)"
DL_1H_BTN = "⏰ 1 saat"
DL_3H_BTN = "⏰ 3 saat"
DL_6H_BTN = "⏰ 6 saat"
DL_1D_BTN = "📅 1 gün"
DL_2D_BTN = "📅 2 gün"
DL_3D_BTN = "📅 3 gün"
DL_7D_BTN = "📅 1 hafta"
DL_14D_BTN = "📅 2 hafta"
DL_CUSTOM_BTN = "✏️ Özel"
ASK_CUSTOM_DEADLINE = "✏️ Süreyi gir:\n\n• Saat: `12h`\n• Gün: `3d`\n• Hafta: `2w`"
DEADLINE_PARSE_ERROR = "❌ Anlaşılmadı. Dene:\n`3d` — 3 gün\n`12h` — 12 saat\n`2w` — 2 hafta"
DEADLINE_TOO_LONG = "❌ Maksimum süre 1 yıl."
CREATE_QUEST_BTN = "📜 Görev Oluştur"
MY_QUESTS_HEADER = "🗡 *Aktif görevlerin:*\n\n"
TIME_LEFT_HOURS = "{hours}sa kaldı"
TIME_LEFT_DAYS = "{days}g kaldı"
TIME_OVERDUE = "süresi geçti"
QUEST_REP_XP_LINE = "+{points} itibar | +{xp} XP | {time_left}\n\n"
FINISH_EARLY_BTN = "✅ «{title}» tamamla"
SUPPORT_BTN = "💪 Destekle"
NEED_VOTES_LINE = "\n\n_Gereken oy: {votes_needed}_"
PROOF_FROM = "{hero_name} kanıtı"
STREAK_CELEBRATION = "🎉 *{streak} art arda zafer!*"
TITLE_GRANTED_GROUP = "🎖 *{hero_name}* «{title_name}» unvanını kazandı!"
REFERRAL_TITLE_GRANTED_MSG = "🎉 Referansın ilk görevini tamamladı! Şu unvanı kazandın: *{title_name}*"
GM_TOP3_CARD_CAPTION = "🎴 *«{card_name}» kartı* lonca ilk 3'ü için!"
SUPPORT_ALREADY_SENT = "💪 Destek zaten gönderildi!"
SUPPORT_SENT = "💪 Takım arkadaşını destekledin!"
SUPPORTED_BY_BTN = "💪 {voter_name} destekledi!"
MEMBER_FALLBACK = "Üye"

HISTORY_EVENT_FALLBACK = "▸ Olay"

# ── Günlük Yükümlülükler (Daily Commitments) ─────────────────

MENU_COMMITMENTS = "📿 Yükümlülükler"

COMMIT_MENU_HEADER = "📿 *Günlük yükümlülüklerin*\n\n"
COMMIT_LIST_ITEM = "▸ *{title}* — 🔥 {streak} gün\n"
COMMIT_EMPTY = "📭 Henüz hiç günlük yükümlülüğün yok.\n\nBu bir görev ya da son tarihli bir iş değil — günlük hayatını şekillendiren şey."
COMMIT_LIMIT_REACHED = "⚠️ Aynı anda en fazla {limit} aktif yükümlülük.\n\nBu sınır bilinçli — aynı anda on alışkanlığa dağılmak işe yaramıyor. Yenisini eklemek istiyorsan birini sil."
COMMIT_ADD_BTN = "➕ Yükümlülük ekle"
COMMIT_ADD_ASK_TITLE = "📿 Yükümlülüğünün adı ne?\n\nÖrneğin: _İngilizce öğren_, _Spor yap_, _Kitap oku_."
COMMIT_ADD_ASK_DESC = "Kısa bir açıklama eklemek ister misin? Yaz, ya da atlamak için /skip gönder."
COMMIT_ADD_TITLE_TOO_LONG = "⚠️ İsim çok uzun (en fazla 100 karakter). Daha kısa bir şey dene."
COMMIT_ADD_DESC_TOO_LONG = "⚠️ Açıklama çok uzun (en fazla 300 karakter). Daha kısa bir şey dene."
COMMIT_CREATED = "✅ *«{title}»* yükümlülüğü eklendi.\n\nBot her gün saat 19:00'da bunu yapıp yapmadığını soracak. Bu yolu seçmeni kimse zorlamadı — ama madem seçtin, kendine karşı dürüst ol."
COMMIT_DELETE_BTN = "🗑 Sil"
COMMIT_DELETE_CONFIRM = "*«{title}»* yükümlülüğünü sil?\n\nGeçmiş ve istatistikler saklanacak, ama bot artık her gün bunu sormayacak."
COMMIT_DELETE_YES_BTN = "🗑 Evet, sil"
COMMIT_DELETE_NO_BTN = "İptal"
COMMIT_DELETED = "🗑 *«{title}»* yükümlülüğü silindi."
COMMIT_STATS_BTN = "📊 İstatistikler"
COMMIT_STATS_TEXT = (
    "📊 *İstatistikler: «{title}»*\n\n"
    "🔥 Güncel seri: *{current_streak}* gün\n"
    "🏆 En iyi seri: *{best_streak}* gün\n"
    "✅ Toplam tamamlanan: *{times_completed}* kez\n"
    "📈 Tamamlama oranı: *%{percentage}*\n"
    "_(oluşturulmasından beri — {days_since_created} gün önce)_"
)
COMMIT_BACK_BTN = "◀ Geri"
COMMIT_DETAILS_HEADER = "📿 *«{title}»*{description_line}\n\n🔥 Seri: *{streak}* gün\n"

# ── Check-in ─────────────────────────────────────────────────

COMMIT_CHECKIN_QUESTION = "⏰ Günlük yükümlülüğünün zamanı geldi.\n\nBugün yaptın mı: *{title}*?"
COMMIT_CHECKIN_YES_BTN = "✅ Evet"
COMMIT_CHECKIN_NO_BTN = "❌ Hayır"
COMMIT_CHECKIN_SNOOZE_BTN = "⏳ Sonra hatırlat"
COMMIT_SNOOZED_MSG = "⏳ Tamam, bir saat sonra hatırlatırım."
COMMIT_CHECKIN_STALE_BTN = "⌛ Bu buton artık eski — menüden yükümlülüklerini tekrar aç."
COMMIT_SNOOZE_REMINDER_QUESTION = "⏰ Söz verdiğim gibi — hatırlatıyorum.\n\nYaptın mı: *{title}*?"

COMMIT_CHECKIN_YES_RESPONSE = "✅ *{title}* — tamamlandı!\n\n🔥 Seri: {streak} gün\n✨ +{xp} XP\n\n_{quote}_"
COMMIT_CHECKIN_NO_RESPONSE = "Anlaşıldı.\n\n_{quote}_"

# Gece yarısı sweep: yükümlülük gün sonuna kadar yanıtsız kaldı
# (Evet/Hayır/Sonra hatırlat) — seri otomatik sıfırlandı, kullanıcıya
# özelden bildirim gönderilir.
COMMIT_MISSED_MIDNIGHT_MSG = "🌙 *«{title}»* — yükümlülük beklemez. Seri sıfırlandı, yanıt verilmedi.\n\nBir dahaki sefere zamanında kontrol etmeye çalış."

# Seri dondurma, dürüst bir "zamanında yanıt verilmedi" yerine otomatik devreye girdi.
COMMIT_STREAK_FREEZE_USED_MSG = "❄️ *«{title}»* — zamanında yanıt vermedin, ama ❄️ seri dondurman {streak} günlük serini kurtardı!\n\nDondurma kalmadı — bir dahaki sefere kendin yanıtla."

GROUP_COMMITMENT_DONE = "📿 *{hero_name}* günlük yükümlülüğünü yerine getirdi: _{title}_."
GROUP_COMMITMENT_MISSED = "📿 Bugün *{hero_name}* günlük yükümlülüğünü kaçırdı: _{title}_."

COMMITMENT_YES_QUOTES = [
    "Sadece senin bildiğin bir sözü tuttun.",
    "Bu sabah kimse görmedi. Ama yine de yaptın.",
    "Bugün kendine ihanet etmedin.",
    "Küçük bir adım, ama seninki.",
    "Lonca bunu sonra öğrenecek. Sen şimdiden biliyorsun.",
    "Bu kahramanlık değil. Sadece dürüstlük.",
    "Bahane aramadın. Sadece yaptın.",
    "Hiçbir ödül tutulan bir sözden daha değerli değildir.",
    "Bu lonca için değil. Olmak istediğin kişi için.",
    "Seri sadece bir sayı. Önemli olan kendine yalan söylememen.",
]

COMMITMENT_NO_QUOTES = [
    "Bugün olmadı. Yarın tekrar deneriz.",
    "Kaçırılan bir gün yolunu tanımlamaz.",
    "Yükümlülüklerini değiştirebilirsin, ama onları kendin seçtiğini unutma.",
    "Bu sadece bir gün. Bir hüküm değil.",
    "Burada kimse seni yargılamayacak.",
    "Seri sıfırlandı. Sen sıfırlanmadın.",
    "Lonca gerçeği görür, mükemmel bir tabloyu değil. Bu da dürüstlüktür.",
    "Olur böyle şeyler. Önemli olan bugün ne olduğu değil, yarın ne olacağı.",
    "Kusursuz olmak zorunda değilsin. Dürüst olmak zorundasın.",
    "Bugün olmasa da yol hâlâ orada.",
]
