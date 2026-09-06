"""
Текст интерфейса. Баланс игры (пороги XP/репутации/наград) — в
app/domain/balance.py, здесь только локализованные названия и строки.
"""
from app.bot.locales import common

DIFFICULTY_LABELS = {'easy': '🟢 Fácil', 'medium': '🟡 Medio', 'hard': '🔴 Difícil'}

LEVEL_NAMES = {
    1: 'Recluta', 2: 'Aventurero', 3: 'Explorador', 4: 'Cazador', 5: 'Leyenda',
    6: 'Veterano', 7: 'Maestro de la Disciplina', 8: 'Héroe del Orden', 9: 'Errante de la Voluntad',
    10: 'Caballero de la Productividad', 11: 'Guardián del Tiempo', 12: 'Estratega', 13: 'Señor de la Guerra',
    14: 'Arconte de la Voluntad', 15: 'Titán de la Disciplina', 16: 'Señor de los Hábitos', 17: 'Guardián Supremo',
    18: 'Inquebrantable', 19: 'Archimago del Enfoque', 20: 'Héroe Legendario', 21: 'Errante Mítico',
    22: 'Inmortal', 23: 'Señor del Tiempo', 24: 'Avatar de la Disciplina', 25: 'Forjador del Destino',
    26: 'Guardián de la Eternidad', 27: 'Demiurgo del Orden', 28: 'Voluntad Absoluta', 29: 'Ser de Leyenda',
    30: 'Señor del Antidoomer',
}
REPUTATION_TITLE_NAMES = [
    'Recluta', 'Aventurero', 'Explorador', 'Cazador', 'Leyenda',
    'Guardián del Honor', 'Pilar de la Comunidad', 'Símbolo de Confianza', 'Leyenda Viviente',
    'Ícono del Gremio', 'Voz del Pueblo',
]


def get_title(reputation: int) -> str:
    return common.get_title(REPUTATION_TITLE_NAMES, reputation)


def get_level_name(level: int) -> str:
    return common.get_level_name(LEVEL_NAMES, level)


CHOOSE_LANGUAGE="🌍 Elige tu idioma:"
LANGUAGE_SET="✅ Idioma: Español"
WELCOME_PRIVATE="⚔️ *Saludos, viajero.*\n\nSoy el Maestro del Gremio Anti-Doomer.\n\n¿Nombre de tu héroe?\n_(Crea un personaje)_"
FREE_TEXT_INVALID = "🚫 Eso no es válido (vacío o solo caracteres especiales). Inténtalo de nuevo."
ASK_MOTIVATION="📜 *Nombre registrado.*\n\n¿Por qué quieres vencer la procrastinación?"
ASK_GOAL="🔥 *Palabras aceptadas.*\n\n*Objetivo principal:*\n\n_(Específico: «lanzar 100 Shorts»)_"
REGISTRATION_DONE="✅ *¡Iniciación completa!*\n\n¡Bienvenido, *{hero_name}*!\n\n🎯 _{main_goal}_\n\nElige tu gremio."
NO_GUILDS_AVAILABLE="🏰 *¡Podrías ser el primero en tu gremio!*\n\nUn gremio significa que tus hábitos no quedan solo entre tú y el bot — tus amigos también los ven, y mantener una racha es más fácil cuando alguien de verdad la sigue.\n\nAñade el bot a tu grupo — el gremio aparece automáticamente en cuanto alguien escriba /join ahí.\n\n¿No es el momento? No pasa nada, empieza solo — puedes unir un gremio cuando quieras desde el menú."
GUILD_JOINED="⚔️ *¡Unido a «{guild_title}»!*\n\n¡Crea tu primera misión!"
ALREADY_IN_GUILD="⚔️ Ya eres miembro."
ONBOARDING_STEP1="🎉 *¡Bienvenido, {hero_name}!*\n\n⚔️ *1/3* — Toca «📜 Nueva Misión»."
ONBOARDING_STEP2="📜 *2/3* — Crea misión, envía prueba, el gremio vota."
ONBOARDING_STEP3="🏆 *3/3* — ¡Rep, XP, Racha!\n\n*«📜 Nueva Misión»!*"
GROUP_WELCOME_BOT="⚔️ *¡Bienvenidos al gremio Anti-Doomer!*\n\nUnirse: 👉 @{bot_username}"
GROUP_NEW_MEMBER="⚔️ *¡Nuevo aventurero!*\n\n*{hero_name}* comienza.\n\n🎯 _{main_goal}_"
GROUP_NEW_QUEST="📜 *¡Nueva misión!*\n\n*{hero_name}*: *«{quest_title}»*\n\n{difficulty} | +{points} | +{xp} XP | {deadline}"
GROUP_QUEST_PENDING_REVIEW="📋 *¡Misión pendiente!*\n\n*{hero_name}*: *«{quest_title}»*\n\n¡Votad!"
GROUP_QUEST_COMPLETED="🏆 *¡Confirmada!*\n\n*{hero_name}*: *«{quest_title}»*\n\n+{points} | +{xp} XP | 🔥{streak}d | Nv.{level} — _{level_name}_"
GROUP_QUEST_FAILED="💔 *No conquistada...*\n\n*{hero_name}*: *«{quest_title}»*\n\n¡El gremio te apoya! 💪"
GROUP_QUEST_REJECTED="❌ *Rechazada.*\n\n*{hero_name}*, la misión *«{quest_title}»* no pasó la revisión. ¡Inténtalo de nuevo!"
GROUP_DAILY_CHECKIN="☀️ *¡Lista diaria!*\n\n¿Qué planes tenéis hoy?"
GROUP_WEEKLY_REPORT="📊 *«{guild_title}» semanal*\n\n🏆 {hero_week} ({points_week})\n🔥 {streak_hero} ({streak}d)\n⚔️ {active_hero} ({quests_count})\n📜 {total_quests}"
ASK_QUEST_TITLE="📜 *Nueva Misión*\n\nNombre o plantilla:"
ASK_QUEST_DESC="📝 Describe — o /skip"
ASK_QUEST_DIFFICULTY="⚔️ Elige dificultad:"
ASK_QUEST_DEADLINE="⏳ ¿Cuánto tiempo tienes?"
ASK_QUEST_DEADLINE_CUSTOM="Ej: `3d` o `12h` o `2w`"
QUEST_TEMPLATES=["📹 Grabar vídeo","📚 Leer libro","🏋️ Gimnasio","💻 Código","📝 Artículo","🎯 Otro..."]
QUEST_CREATED="✅ *¡Misión aceptada!*\n\n*«{quest_title}»*\n{difficulty} | +{points} | +{xp} XP | {deadline}"
QUEST_DEADLINE_NOTIFICATION="⏳ *¡Tiempo agotado!*\n\n*«{quest_title}»*\n\n¡Informa resultados!"
QUEST_REMINDER_24H="⏰ *¡Recordatorio!* *«{quest_title}»* — 1 día. 💪"
QUEST_REMINDER_1H="⚡ *¡Última hora!* *«{quest_title}»* 🔥"
ASK_PROOF="📸 Envía prueba:\n— texto\n— foto (hasta 10 MB)\n— video (hasta 50 MB)\n— archivo (hasta 20 MB)"
QUEST_SENT_FOR_REVIEW="📋 *¡Prueba enviada!*"
QUEST_COMPLETED_PRIVATE="🏆 *¡Felicidades, {hero_name}!*\n\n*«{quest_title}»*\n+{points} | +{xp} XP | 🔥{streak}d | Nv.{level} — _{level_name}_"
QUEST_FAILED_PRIVATE="💪 *Esta vez no.* ¿Listo para el siguiente?"
QUEST_REJECTED_PRIVATE="❌ *Rechazada.* ¡No te rindas!"

# Notificaciones de recompensas
REWARD_SINGLE_TITLE = "🎉 ¡Nueva recompensa!\n\n🏆 Título:\n{title_name}{description_line}\n\nPuedes seleccionarlo con:\n/my_titles"
REWARD_SINGLE_CARD = "🎉 ¡Nueva recompensa!\n\n🛡 Nueva carta:\n{card_name}{description_line}\n\nPuedes seleccionarla con:\n/my_cards"
REWARD_MULTIPLE = "🎉 ¡Has recibido nuevas recompensas!\n\n{items}\n\nAbrir inventario:\n/my_titles\n/my_cards"
INVALID_DATE_FORMAT="❌ Error. Ej: `3d` o `12h`"
DEADLINE_IN_PAST="❌ El plazo no puede estar en el pasado."
NO_ACTIVE_QUESTS="📭 *Sin misiones activas.*\n\n¡Toca «📜 Nueva Misión»!"
PROFILE_TEXT="👤 *Perfil*\n\n🗡 *{hero_name}*\n🎯 _{main_goal}_{extra_lines}\n\n⭐ {level} — _{level_name}_\n✨ {xp} XP\n📊 {reputation}\n🎖 _{title}_\n\n🔥 {current_streak}d (récord: {best_streak})\n\n✅ {quests_done} | ❌ {quests_failed}\n📅 {reg_date}\n\n{achievements_line}"
ACHIEVEMENTS_LINE="🏅 *Logros:* {achievements}"
NO_ACHIEVEMENTS="🏅 *Sin logros aún*"
ACHIEVEMENT_UNLOCKED_PRIVATE="🏅 *¡Nuevo logro!*\n\n{icon} *{name}*\n_{description}_"
ACHIEVEMENT_UNLOCKED_GROUP="🏅 *{hero_name}* logró:\n\n{icon} *{name}*"
ACHIEVEMENTS_CATALOG={"first_quest":{"icon":"⚔️","name":"Primer Paso","description":"Primera misión"},"streak_3":{"icon":"🔥","name":"En Llamas","description":"3 días"},"streak_7":{"icon":"💫","name":"Voluntad","description":"7 días"},"streak_30":{"icon":"👑","name":"Leyenda","description":"30 días"},"quests_5":{"icon":"🗡️","name":"Veterano","description":"5 misiones"},"quests_10":{"icon":"🛡️","name":"Experto","description":"10 misiones"},"quests_25":{"icon":"🏆","name":"Héroe","description":"25 misiones"},"hard_quest":{"icon":"💎","name":"Temerario","description":"Misión difícil"},"hard_quests_5":{"icon":"🐉","name":"Cazador","description":"5 difíciles"},"reputation_100":{"icon":"⭐","name":"Estrella","description":"100 reputación"}}
LEADERBOARD_HEADER="🏆 *«{guild_title}» Líderes*\n\n"
LEADERBOARD_ROW="{rank}. {medal} *{hero_name}* — {reputation} | Nv.{level} _{title}_\n"
LEADERBOARD_EMPTY="😔 Sin miembros."
MEDALS={1:"🥇",2:"🥈",3:"🥉"}

LEADERBOARD_MENU_HEADER = "🏆 *Clasificación*\n"
LEADERBOARD_MENU_BTN = "🏆 Clasificación"
LEADERBOARD_YOUR_GUILD_RANK = "📍 Tu puesto en el gremio «{guild_title}»: *#{rank}* de {total}\n"
LEADERBOARD_NOT_IN_GUILD = "📍 Aún no perteneces a ningún gremio.\n"
LEADERBOARD_XP_BTN = "🌍 Top-10 por XP"
LEADERBOARD_REP_BTN = "🌍 Top-10 por Reputación"
LEADERBOARD_BACK_BTN = "◀️ Volver"
GLOBAL_LEADERBOARD_XP_HEADER = "🌍 *Top-10 Global — por XP*\n\n"
GLOBAL_LEADERBOARD_REP_HEADER = "🌍 *Top-10 Global — por Reputación*\n\n"
GLOBAL_LEADERBOARD_XP_ROW = "{rank}. {medal} *{hero_name}* ({guild_name}) — {xp} XP | Nv.{level}\n"
GLOBAL_LEADERBOARD_REP_ROW = "{rank}. {medal} *{hero_name}* ({guild_name}) — {reputation} rep | _{title}_\n"
GLOBAL_LEADERBOARD_NO_GUILD = "sin gremio"
HISTORY_HEADER="📖 *«{guild_title}» Historia*\n\n"
HISTORY_EMPTY="📭 Sin eventos."
HISTORY_EVENT_TEMPLATES={"new_member":"⚔️ *{hero_name}* se unió","new_quest":"📜 *{hero_name}* tomó «{quest_title}»","quest_completed":"🏆 *{hero_name}* completó «{quest_title}»","quest_failed":"💔 *{hero_name}* falló «{quest_title}»","quest_pending":"📋 *{hero_name}* envió «{quest_title}»","quest_rejected":"❌ Rechazada «{quest_title}»","role_changed":"🛡 Rol de *{hero_name}* cambiado","team_quest":"⚔️ Equipo «{quest_title}»","achievement":"🏅 *{hero_name}* logró algo","commitment_done":"📿 *{hero_name}* cumplió su compromiso «{quest_title}»","commitment_missed":"📿 *{hero_name}* no cumplió su compromiso «{quest_title}»"}
ROLE_OWNER="👑 Propietario"
ROLE_ADMIN="🛡 Admin"
ROLE_MEMBER="⚔️ Miembro"
ROLE_LABELS={"OWNER":ROLE_OWNER,"ADMIN":ROLE_ADMIN,"MEMBER":ROLE_MEMBER}
ROLE_ICONS={"OWNER":"👑","ADMIN":"🛡","MEMBER":"⚔️"}
GUILD_REGISTERED="⚔️ Gremio *{title}* registrado!"
GUILD_ALREADY_EXISTS="⚔️ Gremio *{title}* ya existe!"
SELECT_ACTIVE_GUILD="⚔️ Elige gremio activo:"
ACTIVE_GUILD_SET="✅ Gremio activo: *{title}*"
VOTE_CONFIRM="✅ Confirmar"
VOTE_REJECT="❌ Rechazar"
VOTE_OWN_QUEST="⚠️ No puedes votar tu propia misión."
VOTE_ALREADY="⚠️ Ya votaste."
VOTE_REGISTERED="✅ ¡Voto registrado!"
DONATE_MENU=("💎 *Apoya Anti-Doomer*\n\n"
"*👤 Personal Premium* — {personal_price}⭐ / {personal_days} días:\n"
"▸ Emoji personalizado junto a tu nombre en el perfil y el ranking\n"
"▸ Nota personal (lema) en tu perfil\n"
"▸ Carta exclusiva «Premium» en tu colección\n\n"
"*🏰 Guild Premium* — {guild_price}⭐ / {guild_days} días (para todo el gremio):\n"
"▸ GIFs propios del gremio para éxito/fracaso/apoyo/celebraciones de racha — no los compartidos\n"
"▸ Insignia 🏰 en el ranking y en la tarjeta del gremio\n\n"
"*☕ Solo apoyar* — cualquier cantidad, sin privilegios, de corazón.\n\n"
"Elige cómo apoyar:")
DONATE_PERSONAL_PREMIUM_INFO="👑 *Premium Personal*\n\nPor {days} días: 👑, título, emoji, nota\n\n*{price} ⭐*"
DONATE_GUILD_PREMIUM_INFO="🏰 *Premium Gremio*\n\n{days} días: GIFs, 🏰\n\n*{price} ⭐*"
DONATE_COFFEE_INFO="☕ *Café para autores*\n\nElige cantidad:"
PERSONAL_PREMIUM_ACTIVATED="👑 *¡Premium activado hasta {until}!*\n\nEres *Patrón de Aventureros*.\n\nPersonaliza tu perfil:\n`/set_emoji` — tu propio emoji\n`/set_note texto` — nota personal en tu perfil"
PERSONAL_PREMIUM_EXPIRING_SOON="⏳ *Tu Premium personal termina pronto!*\n\nActivo hasta *{until}*.\nRenuévalo en «💎 Apoyar»."
PERSONAL_PREMIUM_EXPIRING_IN_DAYS="⏳ *¡Tu Premium personal termina en {days} día(s)!*\n\nActivo hasta *{until}*.\nRenuévalo en «💎 Apoyar»."
GUILD_PREMIUM_EXPIRING_IN_DAYS="⏳ *¡El Premium del gremio «{guild_title}» termina en {days} día(s)!*\n\nActivo hasta *{until}*.\nRenuévalo en «💎 Apoyar» para no perder tus GIFs."
GUILD_PREMIUM_EXPIRED="🏰 *El Premium del gremio «{guild_title}» ha expirado.*\n\nLos GIFs propios están ocultos por ahora (se usan los compartidos). Renueva Premium en «💎 Apoyar» — tus GIFs volverán automáticamente."
PERSONAL_PREMIUM_EXPIRED="👑 *Tu Premium personal ha expirado.*\n\nRenuévalo en «💎 Apoyar» para recuperar tu emoji y nota."
GUILD_PREMIUM_ACTIVATED="🏰 *¡Gremio Premium!*\n\n*«{guild_title}»* hasta *{until}*."
GUILD_PREMIUM_ANNOUNCED="🏰 *{hero_name}* apoyó *«{guild_title}»*!\n\nPremium hasta *{until}*! 🎉"
DONATE_THANKS="🙏 *¡Gracias, {hero_name}!*"
GUILD_MEMBERS_HEADER="⚔️ *«{guild_title}» Miembros*\n\n"
GUILD_MEMBERS_EMPTY="😔 Sin miembros."
GUILD_MEMBER_ROW="{role_icon} *{hero_name}* — {title} | {reputation}\n"
HELP_TEXT="📖 *Ayuda*\n\n/start — registro\n/help — ayuda\n/myid — ID\n/members — miembros\n/guild_info — gremio\n/my_titles — títulos\n/my_cards — cartas\n/settings — ajustes\n/stats — estadísticas\n/cancel — cancelar\n\n🟢=+10/+15XP | 🟡=+20/+35XP | 🔴=+40/+70XP"
NOT_REGISTERED="👋 No registrado.\n\nEscribe /start"
NOT_IN_GUILD="🏰 Aún no perteneces a ningún gremio.\n\nPara empezar:\n1. Añade el bot a un grupo.\n2. Escribe /join en el grupo.\n3. Vuelve aquí."
JOIN_GUILD_INSTRUCTIONS="🏰 Aún no perteneces a ningún gremio.\n\nPara empezar:\n1. Añade el bot a un grupo.\n2. Escribe /join en el grupo.\n3. Vuelve aquí."
JOIN_GUILD_BUTTON="🏰 Unirse a un gremio"
JOIN_GUILD_ADD_BOT_BUTTON="➕ Añadir el bot a un grupo"
OPEN_PROFILE_BUTTON="👤 Abrir perfil"
WELCOME_TO_GUILD_MESSAGE="🎉 ¡Bienvenido al gremio!\n\nAhora puedes:\n• crear misiones;\n• completar tareas;\n• conseguir logros;\n• participar en la vida del gremio."
ERROR_GENERIC="⚠️ Error. Inténtalo de nuevo."
REACTION_FIRE="🔥 Apoyar"
REACTION_MUSCLE="💪 Motivar"
REACTION_LAUGH="😂 Bromear"

PROOF_TOO_LARGE = "❌ Archivo demasiado grande (límite: {limit_mb} MB para {kind}).\n\nEnvía un archivo más pequeño o un informe de texto."
PROOF_KIND_PHOTO = "fotos"
PROOF_KIND_VIDEO = "videos"
PROOF_KIND_DOCUMENT = "documentos"

# ── Botones del menú principal (teclado de respuesta) ───────────
MENU_NEW_QUEST     = "📜 Nueva misión"
MENU_MY_QUESTS     = "🗡 Mis misiones"
MENU_LEADERBOARD   = "🏆 Líderes"
MENU_HISTORY       = "📖 Historial del gremio"
MENU_PROFILE       = "👤 Perfil"
MENU_STATS         = "📈 Estadísticas"
MENU_SUPPORT       = "💎 Apoyar"
MENU_HELP          = "❓ Ayuda"
MENU_LEADERBOARD   = "🏆 Clasificación"
MENU_SWITCH_GUILD  = "⚔️ Cambiar gremio"
MENU_SETTINGS      = "⚙️ Ajustes"
MENU_GUILD         = "🏰 Gremio"
PROFILE_SETTINGS_BTN = "⚙️ Ajustes"
PROFILE_STATS_BTN = "📈 Estadísticas"
PROFILE_PETS_BTN = "🐾 Mascotas y equipo"
PROFILE_REFERRALS_BTN = "👥 Referidos"
REFERRAL_INFO_HEADER = "👥 *Tus Referidos*\n\nTu enlace: {link}\n\nConfirmados: *{confirmed}* de {total} invitados\n_(confirmado = completó al menos 1 misión)_\n"
REFERRAL_CONFIRMED_MARK = "✅"
REFERRAL_PENDING_MARK = "⏳"
REFERRAL_ROW = "{status} {hero_name}\n"
PETS_COMING_SOON = "🐾 *Mascotas y equipo*\n\nEsta sección llegará pronto. La base ya está lista — solo falta el contenido."
GUILD_HISTORY_BTN = "📖 Historial"
GUILD_SWITCH_BTN = "🔄 Cambiar de gremio"

# ── Registro: mensajes adicionales ──────────────────────────────
ALREADY_REGISTERED   = "⚔️ ¡Ya estás registrado, *{hero_name}*!\n\nUsa el menú de abajo."
REGISTRATION_ERROR   = "⚠️ Error de registro. Intenta /start de nuevo.\n\n_{error}_"
JOIN_GUILD_ERROR     = "⚠️ Error al unirse. Intenta /start de nuevo.\n\n_{error}_"
REGISTRATION_CANCELLED = "Registro cancelado. Escribe /start"

# ── Ajustes ─────────────────────────────────────────────────
SETTINGS_BTN_NAME     = "✏️ Cambiar nombre de héroe"
SETTINGS_BTN_GOAL      = "🎯 Cambiar objetivo principal"
SETTINGS_BTN_LANG      = "🌍 Cambiar idioma"
SETTINGS_BTN_CLOSE     = "❌ Cerrar"
SETTINGS_MENU_TEXT     = "⚙️ *Ajustes*\n\n🗡 Héroe: *{hero_name}*\n🎯 Objetivo: _{main_goal}_\n🌍 Idioma: {lang_label}\n\n¿Qué quieres cambiar?"
SETTINGS_CLOSED        = "✅ Ajustes cerrados."
SETTINGS_ASK_NAME      = "✏️ *Escribe el nuevo nombre de héroe:*\n_(o /cancel)_"
SETTINGS_ASK_GOAL      = "🎯 *Escribe el nuevo objetivo principal:*\n_(o /cancel)_"
SETTINGS_ASK_LANG      = "🌍 *Elige un idioma:*"
SETTINGS_BACK          = "← Atrás"
SETTINGS_NAME_TOO_LONG = "❌ Máximo 100 caracteres."
SETTINGS_GOAL_TOO_LONG = "❌ Máximo 500 caracteres."
SETTINGS_NAME_CHANGED  = "✅ Nombre cambiado:\n*{old_name}* → *{new_name}*"
SETTINGS_GOAL_CHANGED  = "✅ Objetivo actualizado:\n🎯 _{new_goal}_"
SETTINGS_LANG_CHANGED  = "✅ Idioma cambiado: {lang_label}"
SETTINGS_CANCELLED     = "❌ Cambios cancelados."

PROFILE_ROLE_WORD = "Rol"
PROFILE_TITLE_WORD = "Título"
PROFILE_PATRON_LABEL = "Patrón de Aventureros"

# ── Estadísticas ────────────────────────────────────────────
STATS_TEXT = "📈 *Mis estadísticas*\n\n🗡 Héroe: *{hero_name}*\n📅 Desde: {reg_date}\n\n⭐ Nivel: {level} — _{level_name}_\n{xp_line}\n📊 Reputación: {reputation}{next_title_line}\n\n🔥 Racha actual: {current_streak}d\n🏆 Mejor racha: {best_streak}d\n\n✅ Completadas: {quests_done}\n❌ Fallidas: {quests_failed}\n📈 Éxito: *{rate}%*"
STATS_XP_LEFT      = "✨ XP: {xp} (para nivel {next_level}: faltan {xp_left} XP)"
STATS_XP_MAX       = "✨ XP: {xp} (¡nivel máximo!)"
STATS_NEXT_TITLE   = "\n🎖 Para «{title}»: faltan {rep_left} puntos"

# ── Historial / miembros del gremio ─────────────────────────────
HISTORY_HEADER       = "📖 *Historial del gremio «{guild_title}»*\n\n"
HISTORY_MEMBERS_WORD = "👥 *Miembros:*\n"
HISTORY_OWNER_LINE   = "  👑 {owner_name} — {owner_label}\n"
HISTORY_ADMIN_LINE   = "  🛡 {admin_name} — {admin_label}\n"
HISTORY_MEMBER_COUNT = "  ⚔️ Miembros: {count}\n\n"
LABEL_OWNER          = "Propietario"
LABEL_ADMIN          = "Administrador"
NO_OWNER_PLACEHOLDER = "—"
MEMBERS_HEADER       = "⚔️ *Miembros del gremio «{guild_title}»*\n\n"

# ── guild_manage.py: управление гильдией ────────────────────────
GM_STATS_FORBIDDEN = "🛡 Solo el propietario y los administradores pueden ver las estadísticas."
GM_ONLY_OWNER_PROMOTE = "👑 Solo el propietario puede nombrar administradores."
GM_ONLY_OWNER_ROLES = "👑 Solo el propietario puede cambiar los roles."
GM_PROMOTE_USAGE = "Uso: `/promote Nombre_del_héroe`"
GM_DEMOTE_USAGE = "Uso: `/demote Nombre_del_héroe`"
GM_HERO_NOT_FOUND_IN_GUILD = "❌ Héroe *{hero_name}* no encontrado en el gremio."
GM_HERO_NOT_FOUND = "❌ Héroe *{hero_name}* no encontrado."
GM_CANNOT_CHANGE_OWNER = "❌ No se puede cambiar el rol del propietario."
GM_CANNOT_DEMOTE = "❌ Solo puedes degradar a un Administrador."
GM_PROMOTED = "🛡 ¡*{hero_name}* ahora es Administrador del gremio!"
GM_DEMOTED = "⚔️ *{hero_name}* ahora es Miembro del gremio."
GM_GUILD_INFO_TEXT = "🏰 *Gremio «{guild_title}»*{premium_line}\n\n👑 Propietario: *{owner_name}*\n👥 Miembros: *{member_count}*\n📜 Misiones completadas: *{total_quests}*\n📅 Fundado: {created_at}\n\n🏆 *Top 3:*\n{top3_text}"
GM_GUILD_PREMIUM_LINE = "\n🏰 *Premium* hasta {until}"
GM_TOP3_ROW = "  {medal} {hero_name} — {reputation} pts\n"
GM_TOP3_EMPTY = "  Aún no hay datos"
GM_STATS_TEXT = "📊 *Estadísticas del gremio «{guild_title}»*\n_(últimos 7 días)_\n\n👥 Miembros: *{member_count}*\n✅ Misiones completadas: *{completed_week}*\n❌ Misiones fallidas: *{failed_week}*\n🔥 Racha media: *{avg_streak} días*\n\n😴 *Inactivos 3+ días:*\n{inactive_names}"
GM_ALL_ACTIVE = "¡Todos están activos! 🎉"
GM_UPLOAD_PREMIUM_REQUIRED = "🏰 *Los GIF personalizados requieren Premium de gremio.*\n\nToca «{support_btn}» para saber más."
GM_UPLOAD_USAGE = "Uso:\n`/upload_gif success` — GIF de éxito\n`/upload_gif fail` — GIF de fallo\n`/upload_gif support` — GIF de apoyo"
GM_UPLOAD_TYPE_SUCCESS = "🏆 de éxito"
GM_UPLOAD_TYPE_FAIL = "💔 de fallo"
GM_UPLOAD_TYPE_SUPPORT = "💪 de apoyo"
GM_UPLOAD_TYPE_CELEBRATION = "🎉 de celebración (cada 5 victorias seguidas)"
GM_UPLOAD_PROMPT = "📤 *Subiendo GIF {label}*\n\nActualmente: *{count}/{max}*\n\nEnvía cualquier animación de Telegram — mostraré una vista previa y pediré confirmación.\nO escribe /cancel para cancelar."
GM_UPLOAD_NOT_ANIMATION = "❌ Esto no es una animación de Telegram. Envía un GIF, una animación integrada o un mp4 corto."
GM_UPLOAD_CONFIRM_CAPTION = "📎 *{file_name}*\n\n¿Añadir este GIF a la biblioteca del gremio?"
GM_UPLOAD_BTN_ADD = "✅ Añadir a la biblioteca"
GM_UPLOAD_BTN_CANCEL = "❌ Cancelar"
GM_UPLOAD_CANCELLED = "❌ Subida cancelada."
GM_UPLOAD_LIMIT_REACHED = "❌ Límite alcanzado — máximo {max} GIF por tipo."
GM_UPLOAD_ADDED = "✅ ¡*{file_name}* añadido a la biblioteca del gremio!"
GM_MYGIFS_FORBIDDEN = "🛡 La biblioteca solo está disponible para el propietario y los administradores."
GM_MYGIFS_PREMIUM_REQUIRED = "🏰 La biblioteca requiere Premium de gremio."
GM_MYGIFS_HEADER = "🎬 *Biblioteca del gremio «{guild_title}»*\n\n"
GM_MYGIFS_DELETE_HINT = "\nPara eliminar: `/delete_gif <id>`"
GM_DELETE_FORBIDDEN = "🛡 Solo el propietario y los administradores pueden eliminar GIF."
GM_DELETE_USAGE = "Uso: `/delete_gif <id>`\n\nVe el ID en `/my_gifs`"
GM_DELETE_DONE = "✅ GIF eliminado."
GM_DELETE_NOT_FOUND = "❌ GIF no encontrado. Verifica el ID con `/my_gifs`"

# ── guild.py: регистрация/вступление в группе ────────────────────
GUILD_CMD_GROUP_ONLY = "Este comando debe usarse en un grupo."
JOIN_CMD_GROUP_ONLY = "Este comando debe usarse en el grupo del gremio."
GUILD_NOT_REGISTERED_YET = "⚔️ Este grupo aún no está registrado.\nEscribe /register_guild"
JOIN_NEED_PRIVATE_REGISTER = "⚔️ ¡Primero regístrate con el bot en un chat privado!\nAbre @{bot_username} y escribe /start"
JOIN_ALREADY_MEMBER = "⚔️ *{hero_name}*, ¡ya estás en el gremio «{guild_title}»!\nGremio activo actualizado ✅"
JOIN_SUCCESS_GROUP = "⚔️ ¡*{hero_name}* se unió al gremio «{guild_title}»! ✅"

# ── inventory.py: титулы/карточки/emoji/заметка ──────────────────
INV_NOT_REGISTERED_SHORT = "Escribe /start para registrarte."
INV_TITLES_EMPTY = "🎖 *Tu colección de títulos está vacía.*\n\nLos títulos se otorgan por participar en eventos y concursos del gremio."
INV_MY_TITLES_HEADER = "🎖 *Tus títulos:*\n\n"
INV_SELECT_BTN = "Elegir «{name}»"
INV_TITLE_SET = "✅ Título activo: *«{name}»*"
INV_TITLE_NOT_FOUND = "❌ Título no encontrado."
INV_CARDS_EMPTY = "🎴 *Tu colección de cartas está vacía.*\n\nLas cartas se otorgan por participar en eventos del gremio."
INV_MY_CARDS_HEADER = "🎴 *Tus cartas:*\n\n"
INV_CARD_SET = "✅ Carta activa: *«{name}»*"
INV_CARD_NOT_FOUND = "❌ Carta no encontrada."
INV_EMOJI_PREMIUM_REQUIRED = "👑 El emoji personalizado requiere *Premium Personal*.\n\nToca «{support_btn}» para saber más."
INV_EMOJI_PROMPT = "⚔️ *Elige tu emoji personalizado:*\n\nAparecerá junto a tu nombre en el perfil y en la clasificación."
INV_EMOJI_INVALID = "❌ Emoji no válido."
INV_EMOJI_SET = "✅ Tu emoji personalizado: *{emoji}*"
INV_NOTE_PREMIUM_REQUIRED = "👑 La nota personal requiere *Premium Personal*."
INV_NOTE_EMPTY_ERROR = "❌ La nota no puede estar vacía.\nEscribe algo después del comando, por ejemplo:\n`/set_note Tu lema aquí`"
INV_NOTE_SAVED = "✅ Nota personal guardada:\n_{note}_"
INV_NOTE_TRUNCATED = "✂️ Tu nota tenía más de 60 caracteres — la recorté."
INV_NOTE_PROMPT = "📝 Escribe tu nota después del comando:\n`/set_note Tu lema aquí` (hasta 60 caracteres)"

# ── donate.py: остальные строки ───────────────────────────────
DONATE_PERSONAL_ACTIVE_UNTIL = "👑 Premium Personal — activo hasta {until} ✅"
DONATE_PERSONAL_ACTIVE = "👑 Premium Personal — activo ✅"
DONATE_PERSONAL_BTN = "👑 Premium Personal — {price} ⭐ / {days} días"
DONATE_PERSONAL_EXTEND_BTN = "👑 Renovar Premium Personal (+{days} días) — {price} ⭐"
DONATE_GUILD_EXTEND_BTN = "🏰 Extender Premium de gremio (+{days} días) — {price} ⭐"
DONATE_GUILD_ACTIVE_UNTIL_BTN = "✅ Premium de gremio activo hasta {until}"
DONATE_GUILD_BTN = "🏰 Premium de gremio — {price} ⭐ / {days} días"
DONATE_COFFEE_BTN = "☕ Invita un café a los autores"
DONATE_PAY_STARS_BTN = "⭐ Pagar {price} Stars"
DONATE_BACK_BTN = "← Atrás"
DONATE_PERSONAL_ACTIVE_ALERT = "👑 ¡Tu Premium Personal está activo hasta {until}!"
DONATE_PERSONAL_ACTIVE_ALERT_NO_DATE = "👑 ¡Tu Premium Personal ya está activo!"
DONATE_GUILD_ACTIVE_ALERT = "🏰 El Premium de gremio está activo hasta {until}"
DONATE_GUILD_OWNER_ONLY = "🏰 Solo el líder del gremio puede comprar Guild Premium."
DONATE_COFFEE_15 = "☕ 15 ⭐"
DONATE_COFFEE_30 = "☕ 30 ⭐"
DONATE_COFFEE_50 = "☕ 50 ⭐"
DONATE_INVOICE_PERSONAL_TITLE = "👑 Premium Personal — Anti-Doomer"
DONATE_INVOICE_PERSONAL_DESC = "Patrón de Aventureros por {days} días: emoji, nota, insignia"
DONATE_INVOICE_PERSONAL_LABEL = "Premium Personal"
DONATE_INVOICE_GUILD_TITLE = "🏰 Premium de gremio — Anti-Doomer"
DONATE_INVOICE_GUILD_DESC = "GIF personalizados y ventajas para todo el gremio durante {days} días"
DONATE_INVOICE_GUILD_LABEL = "Premium de gremio"
DONATE_INVOICE_COFFEE_TITLE = "☕ Café para los autores — Anti-Doomer"
DONATE_INVOICE_COFFEE_DESC = "Apoyo a los autores del proyecto"
DONATE_INVOICE_COFFEE_LABEL = "Café"
DONATE_CARD_ADDED_CAPTION = "🎴 *¡Carta «{card_name}» añadida a tu colección!*\n\nActívala: /my_cards"

# ── quest.py: оставшиеся строки ───────────────────────────────
BTN_CANCEL = "❌ Cancelar"
DEADLINE_IN_HOURS_0 = "en 0h"
DEADLINE_IN_HOURS = "en {hours}h"
DEADLINE_IN_DAYS = "en {days}d"
QUEST_CREATION_CANCELLED = "❌ Creación de misión cancelada."
ACTION_CANCELLED = "❌ Acción cancelada."
ASK_QUEST_TITLE_PLAIN = "📜 Escribe el título de la misión:"
DIFF_EASY_BTN = "🟢 Fácil (+10)"
DIFF_MEDIUM_BTN = "🟡 Media (+20)"
DIFF_HARD_BTN = "🔴 Difícil (+40)"
DL_1H_BTN = "⏰ 1 hora"
DL_3H_BTN = "⏰ 3 horas"
DL_6H_BTN = "⏰ 6 horas"
DL_1D_BTN = "📅 1 día"
DL_2D_BTN = "📅 2 días"
DL_3D_BTN = "📅 3 días"
DL_7D_BTN = "📅 1 semana"
DL_14D_BTN = "📅 2 semanas"
DL_CUSTOM_BTN = "✏️ Personalizado"
ASK_CUSTOM_DEADLINE = "✏️ Escribe el plazo:\n\n• Horas: `12h`\n• Días: `3d`\n• Semanas: `2w`"
DEADLINE_PARSE_ERROR = "❌ No entendí. Prueba:\n`3d` — 3 días\n`12h` — 12 horas\n`2w` — 2 semanas"
DEADLINE_TOO_LONG = "❌ El plazo máximo es 1 año."
CREATE_QUEST_BTN = "📜 Crear misión"
MY_QUESTS_HEADER = "🗡 *Tus misiones activas:*\n\n"
TIME_LEFT_HOURS = "quedan {hours}h"
TIME_LEFT_DAYS = "quedan {days}d"
TIME_OVERDUE = "vencido"
QUEST_REP_XP_LINE = "+{points} rep | +{xp} XP | {time_left}\n\n"
FINISH_EARLY_BTN = "✅ Completar «{title}»"
SUPPORT_BTN = "💪 Apoyar"
NEED_VOTES_LINE = "\n\n_Votos necesarios: {votes_needed}_"
PROOF_FROM = "Prueba de {hero_name}"
STREAK_CELEBRATION = "🎉 *¡{streak} victorias seguidas!*"
TITLE_GRANTED_GROUP = "🎖 ¡*{hero_name}* obtuvo el título «{title_name}»!"
REFERRAL_TITLE_GRANTED_MSG = "🎉 ¡Tu referido completó su primera misión! Ganaste el título: *{title_name}*"
GM_TOP3_CARD_CAPTION = "🎴 *¡Carta «{card_name}»* por el top-3 del gremio!"
SUPPORT_ALREADY_SENT = "💪 ¡El apoyo ya fue enviado!"
SUPPORT_SENT = "💪 ¡Apoyaste a tu compañero!"
SUPPORTED_BY_BTN = "💪 ¡{voter_name} apoyó!"
MEMBER_FALLBACK = "Miembro"

HISTORY_EVENT_FALLBACK = "▸ Evento"

# ── Compromisos diarios (Daily Commitments) ──────────────────

MENU_COMMITMENTS = "📿 Compromisos"

COMMIT_MENU_HEADER = "📿 *Tus compromisos diarios*\n\n"
COMMIT_LIST_ITEM = "▸ *{title}* — 🔥 {streak} días\n"
COMMIT_EMPTY = "📭 Todavía no tienes ningún compromiso diario.\n\nEsto no es una misión ni una tarea con fecha límite — es lo que da forma a tu día a día."
COMMIT_LIMIT_REACHED = "⚠️ Máximo {limit} compromisos activos a la vez.\n\nEs un límite intencional — dispersarse en diez hábitos a la vez no funciona. Elimina uno si quieres añadir otro."
COMMIT_ADD_BTN = "➕ Añadir compromiso"
COMMIT_ADD_ASK_TITLE = "📿 ¿Cómo se llama tu compromiso?\n\nPor ejemplo: _Aprender inglés_, _Entrenar_, _Leer un libro_."
COMMIT_ADD_ASK_DESC = "¿Quieres añadir una breve descripción? Escríbela, o envía /skip para omitir."
COMMIT_ADD_TITLE_TOO_LONG = "⚠️ El nombre es demasiado largo (máximo 100 caracteres). Prueba algo más corto."
COMMIT_ADD_DESC_TOO_LONG = "⚠️ La descripción es demasiado larga (máximo 300 caracteres). Prueba algo más corto."
COMMIT_CREATED = "✅ Compromiso *«{title}»* añadido.\n\nCada día a las 19:00 el bot te preguntará si lo cumpliste. Nadie te obligó a elegir este camino — pero ya que lo hiciste, sé honesto contigo mismo."
COMMIT_DELETE_BTN = "🗑 Eliminar"
COMMIT_DELETE_CONFIRM = "¿Eliminar el compromiso *«{title}»*?\n\nEl historial y las estadísticas se conservarán, pero el bot dejará de preguntarte por él cada día."
COMMIT_DELETE_YES_BTN = "🗑 Sí, eliminar"
COMMIT_DELETE_NO_BTN = "Cancelar"
COMMIT_DELETED = "🗑 Compromiso *«{title}»* eliminado."
COMMIT_STATS_BTN = "📊 Estadísticas"
COMMIT_STATS_TEXT = (
    "📊 *Estadísticas: «{title}»*\n\n"
    "🔥 Racha actual: *{current_streak}* días\n"
    "🏆 Mejor racha: *{best_streak}* días\n"
    "✅ Completado en total: *{times_completed}* veces\n"
    "📈 Porcentaje de cumplimiento: *{percentage}%*\n"
    "_(desde su creación — hace {days_since_created} días)_"
)
COMMIT_BACK_BTN = "◀ Atrás"
COMMIT_DETAILS_HEADER = "📿 *«{title}»*{description_line}\n\n🔥 Racha: *{streak}* días\n"

# ── Check-in ─────────────────────────────────────────────────

COMMIT_CHECKIN_QUESTION = "⏰ Es hora de tu compromiso diario.\n\n¿Hoy hiciste: *{title}*?"
COMMIT_CHECKIN_YES_BTN = "✅ Sí"
COMMIT_CHECKIN_NO_BTN = "❌ No"
COMMIT_CHECKIN_SNOOZE_BTN = "⏳ Recuérdamelo más tarde"
COMMIT_SNOOZED_MSG = "⏳ Vale, te lo recordaré en una hora."
COMMIT_CHECKIN_STALE_BTN = "⌛ Este botón ya caducó — abre tus compromisos de nuevo desde el menú."
COMMIT_SNOOZE_REMINDER_QUESTION = "⏰ Como prometí — aquí está tu recordatorio.\n\n¿Hiciste: *{title}*?"

COMMIT_CHECKIN_YES_RESPONSE = "✅ *{title}* — ¡hecho!\n\n🔥 Racha: {streak} días\n✨ +{xp} XP\n\n_{quote}_"
COMMIT_CHECKIN_NO_RESPONSE = "Entendido.\n\n_{quote}_"

# Barrido de medianoche: el compromiso quedó sin respuesta (Sí/No/Recordar
# más tarde) hasta el final del día — racha reiniciada automáticamente,
# se notifica al usuario por privado.
COMMIT_MISSED_MIDNIGHT_MSG = "🌙 *«{title}»* — el compromiso no espera. Racha reiniciada, no hubo respuesta.\n\nLa próxima vez intenta revisar a tiempo."

# El congelador de racha se activó automáticamente en lugar de un "no respondiste a tiempo" honesto.
COMMIT_STREAK_FREEZE_USED_MSG = "❄️ *«{title}»* — no respondiste a tiempo, ¡pero tu ❄️ congelador de racha salvó tu racha de {streak} días!\n\nYa no te quedan congeladores — la próxima vez responde tú mismo."

GROUP_COMMITMENT_DONE = "📿 *{hero_name}* cumplió su compromiso diario: _{title}_."
GROUP_COMMITMENT_MISSED = "📿 Hoy *{hero_name}* no cumplió su compromiso diario: _{title}_."

COMMITMENT_YES_QUOTES = [
    "Cumpliste una promesa que solo tú estabas observando.",
    "Nadie lo vio esta mañana. Pero lo hiciste de todos modos.",
    "Hoy no te traicionaste a ti mismo.",
    "Un paso pequeño, pero tuyo.",
    "El gremio lo sabrá después. Tú ya lo sabes ahora.",
    "Esto no es heroico. Es solo honestidad.",
    "No buscaste excusas. Simplemente lo hiciste.",
    "Ninguna recompensa vale más que una promesa cumplida.",
    "Esto no es por el gremio. Es por quién quieres ser.",
    "Una racha es solo un número. Lo que importa es que no te mentiste.",
]

COMMITMENT_NO_QUOTES = [
    "Hoy no salió. Mañana lo intentamos de nuevo.",
    "Un día perdido no define tu camino.",
    "Puedes cambiar tus compromisos, pero no olvides que tú los elegiste.",
    "Es solo un día. No una sentencia.",
    "Nadie aquí te va a juzgar.",
    "La racha se reinició. Tú no.",
    "El gremio ve la verdad, no una imagen perfecta. Eso también es honestidad.",
    "Pasa. La pregunta no es qué pasó hoy, sino qué pasará mañana.",
    "No tienes que ser perfecto. Tienes que ser honesto.",
    "Aunque no sea hoy, el camino sigue ahí.",
]
