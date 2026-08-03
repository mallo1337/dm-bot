from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def main_menu():
    keyboard = [
        [InlineKeyboardButton("👤 Профиль", callback_data="profile", style="primary")],
        [InlineKeyboardButton("🏆 Топ игроков", callback_data="top", style="primary")],
        [InlineKeyboardButton("⚙️ Настройки", callback_data="settings", style="primary")],
        [InlineKeyboardButton("❓ Помощь", callback_data="help", style="primary")],
    ]
    return InlineKeyboardMarkup(keyboard)

def back_to_menu():
    keyboard = [[InlineKeyboardButton("🔙 Главное меню", callback_data="menu", style="primary")]]
    return InlineKeyboardMarkup(keyboard)

def profile_menu():
    keyboard = [
        [InlineKeyboardButton("📊 Статистика", callback_data="stats", style="primary")],
        [InlineKeyboardButton("🔙 Назад", callback_data="menu", style="primary")],
    ]
    return InlineKeyboardMarkup(keyboard)

def settings_menu():
    keyboard = [
        [InlineKeyboardButton("✏️ Сменить ник", callback_data="change_name", style="primary")],
        [InlineKeyboardButton("🔔 Уведомления", callback_data="toggle_notifications", style="primary")],
        [InlineKeyboardButton("🔙 Назад", callback_data="menu", style="primary")],
    ]
    return InlineKeyboardMarkup(keyboard)

def subscription_check():
    keyboard = [[
        InlineKeyboardButton("📢 Подписаться на канал", url="https://t.me/asasasawdwd", style="success"),
        InlineKeyboardButton("✅ Проверить подписку", callback_data="check_sub", style="primary")
    ]]
    return InlineKeyboardMarkup(keyboard)