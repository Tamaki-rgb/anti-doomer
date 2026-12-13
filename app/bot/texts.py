"""Тексты обновления 2.0 (ru, en, es, kk, tr)."""
import random

_LANGS = ("ru", "en", "es", "kk", "tr")


def _t(*values):
    return dict(zip(_LANGS, values))


TEXTS = {
    "CHOOSE_MODE": _t(
        "🎮 Как будешь играть?\n\n🏰 Наша гильдия — вступи по ссылке (если бот не заметил, напиши там /join)\n➕ Своя группа — добавь туда бота\n🧍 Соло — задания проверит сам Создатель",
        "🎮 How will you play?\n\n🏰 Our guild: join by the link (if the bot misses it, type /join there)\n➕ Your group: add the bot to it\n🧍 Solo: the Creator checks your quests",
        "🎮 ¿Cómo vas a jugar?\n\n🏰 Nuestro gremio: entra por el enlace (si el bot no lo nota, escribe /join allí)\n➕ Tu grupo: añade el bot\n🧍 Solo: el Creador revisa tus misiones",
        "🎮 Қалай ойнайсың?\n\n🏰 Біздің гильдия — сілтемемен қосыл (бот байқамаса, сонда /join жаз)\n➕ Өз тобың — ботты сонда қос\n🧍 Жалғыз — тапсырманы Жаратушының өзі тексереді",
        "🎮 Nasıl oynayacaksın?\n\n🏰 Bizim lonca: linkle katıl (bot fark etmezse orada /join yaz)\n➕ Kendi grubun: botu ekle\n🧍 Solo: görevlerini Yaratıcı kontrol eder"),
    "BTN_OFFICIAL": _t("🏰 Наша гильдия", "🏰 Our guild", "🏰 Nuestro gremio", "🏰 Біздің гильдия", "🏰 Bizim lonca"),
    "BTN_SOLO": _t("🧍 Играть соло", "🧍 Play solo", "🧍 Jugar solo", "🧍 Жалғыз ойнау", "🧍 Solo oyna"),
    "SOLO_ON": _t(
        "🧍 Соло-режим включён. Создай первый квест — это минута!",
        "🧍 Solo mode on. Create your first quest, it takes a minute!",
        "🧍 Modo solo activado. ¡Crea tu primera misión en un minuto!",
        "🧍 Жалғыз режим қосылды. Алғашқы квестіңді құр — бір минут!",
        "🧍 Solo mod açık. İlk görevini oluştur, bir dakika sürer!"),
    "SENT_TO_CREATOR": _t(
        "👁 Отправлено! Сам Создатель проверит твоё задание.",
        "👁 Sent! The Creator himself will check your quest.",
        "👁 ¡Enviado! El Creador en persona revisará tu misión.",
        "👁 Жіберілді! Тапсырмаңды Жаратушының өзі тексереді.",
        "👁 Gönderildi! Görevini bizzat Yaratıcı kontrol edecek."),
    "NEED_MEDIA": _t(
        "📸 Текст не принимается. Пришли фото, видео или PDF. Отмена: /cancel",
        "📸 Text is not accepted. Send a photo, video or PDF. Cancel: /cancel",
        "📸 No se acepta texto. Envía foto, video o PDF. Cancelar: /cancel",
        "📸 Мәтін қабылданбайды. Фото, видео немесе PDF жібер. Болдырмау: /cancel",
        "📸 Metin kabul edilmez. Fotoğraf, video veya PDF gönder. İptal: /cancel"),
    "QUEST_CLOSED": _t("Этот квест уже закрыт или на проверке.", "This quest is already closed or under review.",
        "Esta misión ya está cerrada o en revisión.", "Бұл квест жабылған немесе тексерілуде.", "Bu görev kapanmış veya incelemede."),
    "RELEASE": _t(
        "🚀 Anti-Doomer обновился!\n\n🧍 Соло-режим: играй без гильдии\n🏰 Официальная гильдия в один тап\n📸 Доказательства только фото, видео или PDF\n❄️ Тебе начислено +3 фриза стрика\n\nВозвращайся и проверь себя.",
        "🚀 Anti-Doomer is updated!\n\n🧍 Solo mode\n🏰 Official guild in one tap\n📸 Proof is now photo, video or PDF only\n❄️ You got +3 streak freezes\n\nCome back and test yourself.",
        "🚀 ¡Anti-Doomer se actualizó!\n\n🧍 Modo solo\n🏰 Gremio oficial en un toque\n📸 Pruebas solo en foto, video o PDF\n❄️ Recibiste +3 congelaciones de racha\n\nVuelve y ponte a prueba.",
        "🚀 Anti-Doomer жаңарды!\n\n🧍 Жалғыз режим\n🏰 Ресми гильдия бір батырмамен\n📸 Дәлел тек фото, видео немесе PDF\n❄️ Саған +3 стрик фриз берілді\n\nҚайт та, өзіңді сына.",
        "🚀 Anti-Doomer güncellendi!\n\n🧍 Solo mod\n🏰 Resmi lonca tek dokunuşla\n📸 Kanıt sadece fotoğraf, video veya PDF\n❄️ Sana +3 seri dondurma verildi\n\nGeri dön ve kendini sına."),
    "RELEASE_GUILD": _t(
        "🚀 Anti-Doomer обновился!\n\n📸 Доказательства теперь только фото, видео или PDF\n❄️ Все игроки получили +3 фриза стрика\n\nКто первым закроет квест после обновления?",
        "", "", "", ""),
}

NUDGES = {
    "ru": [
        "👀 {name}, ты правда сдался? Твоя цель «{goal}» сама себя не выполнит.",
        "📱 {name}, лента опять победила? Докажи, что нет: один квест.",
        "🐌 {name}, пока ты «начнёшь с понедельника», другие растут в рейтинге.",
        "🤨 {name}, «{goal}» — это была цель или просто красивые слова?",
        "⏳ {name}, через год ты пожалеешь, что не начал сегодня. Спорим?",
    ],
    "en": [
        "👀 {name}, did you really give up? “{goal}” won't do itself.",
        "📱 {name}, did the feed win again? Prove it didn't: one quest.",
        "🤨 {name}, was “{goal}” a goal or just nice words?",
    ],
    "es": [
        "👀 {name}, ¿de verdad te rendiste? «{goal}» no se hará sola.",
        "📱 {name}, ¿otra vez ganó el feed? Demuestra que no: una misión.",
        "🤨 {name}, ¿«{goal}» era una meta o solo palabras bonitas?",
    ],
    "kk": [
        "👀 {name}, шынымен берілдің бе? «{goal}» өздігінен орындалмайды.",
        "📱 {name}, лента тағы жеңді ме? Олай емес екенін дәлелде: бір квест.",
        "🤨 {name}, «{goal}» мақсат па еді, әлде жай әдемі сөз бе?",
    ],
    "tr": [
        "👀 {name}, gerçekten pes mi ettin? “{goal}” kendiliğinden olmaz.",
        "📱 {name}, akış yine mi kazandı? Aksini kanıtla: tek görev.",
        "🤨 {name}, “{goal}” bir hedef miydi, yoksa sadece güzel sözler mi?",
    ],
}


def tx(lang: str, key: str) -> str:
    values = TEXTS[key]
    return values.get(lang) or values["en"]


def nudge(lang: str, name: str, goal: str) -> str:
    return random.choice(NUDGES.get(lang, NUDGES["en"])).format(name=name, goal=goal)
