from telegram import ReplyKeyboardMarkup

from app.bot.locales import en as default_t


def main_menu_keyboard(t=default_t) -> ReplyKeyboardMarkup:
    """
    Упрощённая раскладка (было 5 рядов/10 кнопок — перегружало пользователя,
    см. диалог с пользователем). Настройки/статистика/питомцы теперь внутри
    Профиля, история/смена гильдии — внутри Гильдии (инлайн-кнопки под
    соответствующими сообщениями), создание квеста — кнопка внутри "Мои квесты".

    Лидерборд — ОТДЕЛЬНАЯ строка в нижнем меню (не инлайн-кнопка внутри "Мои
    квесты", как было в предыдущей версии — перенесено обратно по явной
    просьбе пользователя, это осознанное решение, не забытая уборка).
    """
    return ReplyKeyboardMarkup(
        [
            [t.MENU_MY_QUESTS, t.MENU_COMMITMENTS],
            [t.MENU_GUILD, t.MENU_PROFILE],
            [t.MENU_SUPPORT, t.MENU_HELP],
            [t.MENU_LEADERBOARD],
        ],
        resize_keyboard=True,
    )
