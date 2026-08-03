import asyncio
import os
import threading
from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters

from config import TELEGRAM_TOKEN, CHANNEL_USERNAME
from database import Database
from keyboards import *

db = Database()

# ---------- ПРОВЕРКА ПОДПИСКИ ----------
async def check_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user_id = update.effective_user.id
    try:
        member = await context.bot.get_chat_member(chat_id=CHANNEL_USERNAME, user_id=user_id)
        return member.status in ["member", "administrator", "creator"]
    except:
        return False

# ---------- КОМАНДЫ ----------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await db.register_player(user.id, user.username)

    if not await check_subscription(update, context):
        await update.message.reply_text(
            "❗ Чтобы пользоваться ботом, подпишись на наш канал!",
            reply_markup=subscription_check()
        )
        return

    await update.message.reply_text(
        f"👋 Привет, {user.first_name}!\n\n"
        "🎮 Добро пожаловать в DM-бот!\n"
        "Выбери действие:",
        reply_markup=main_menu()
    )

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    player = await db.get_player(user_id)
    if not player:
        await update.message.reply_text("❌ Профиль не найден.")
        return

    text = (
        f"👤 **Твой профиль**\n"
        f"🆔 ID: `{player['tg_id']}`\n"
        f"📛 Ник: @{player['username'] or 'Нет'}\n"
        f"✏️ Имя: {player['display_name']}\n"
        f"🏅 ELO: {player['elo']}\n"
        f"⚔️ Матчей: {player['matches']}\n"
        f"💀 Килы: {player['kills']} | ☠️ Смерти: {player['deaths']}\n"
        f"📊 K/D: {player['kills'] / player['deaths'] if player['deaths'] > 0 else player['kills']:.2f}\n"
        f"💎 Премиум: {'✅ Да' if player['is_premium'] else '❌ Нет'}\n"
        f"🔔 Уведомления: {'Вкл' if player['notifications_enabled'] else 'Выкл'}"
    )
    await update.message.reply_text(text, reply_markup=profile_menu())

async def settings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⚙️ **Настройки**", reply_markup=settings_menu())

async def top(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🏆 **Топ игроков**\n(скоро будет)", reply_markup=back_to_menu())

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "❓ **Помощь**\nЗдесь будут инструкции по боту.",
        reply_markup=back_to_menu()
    )

# ---------- ОБРАБОТЧИКИ КНОПОК ----------
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = update.effective_user.id

    if query.data == "check_sub":
        if await check_subscription(update, context):
            await query.edit_message_text("✅ Спасибо за подписку!", reply_markup=main_menu())
        else:
            await query.answer("❌ Ты ещё не подписан!", show_alert=True)

    elif query.data == "menu":
        await query.edit_message_text("🎮 Главное меню:", reply_markup=main_menu())

    elif query.data == "profile":
        player = await db.get_player(user_id)
        if not player:
            await query.edit_message_text("❌ Профиль не найден.")
            return
        text = (
            f"👤 **Твой профиль**\n"
            f"🆔 ID: `{player['tg_id']}`\n"
            f"📛 Ник: @{player['username'] or 'Нет'}\n"
            f"✏️ Имя: {player['display_name']}\n"
            f"🏅 ELO: {player['elo']}\n"
            f"⚔️ Матчей: {player['matches']}\n"
            f"💀 Килы: {player['kills']} | ☠️ Смерти: {player['deaths']}\n"
            f"📊 K/D: {player['kills'] / player['deaths'] if player['deaths'] > 0 else player['kills']:.2f}\n"
            f"💎 Премиум: {'✅ Да' if player['is_premium'] else '❌ Нет'}\n"
            f"🔔 Уведомления: {'Вкл' if player['notifications_enabled'] else 'Выкл'}"
        )
        await query.edit_message_text(text, reply_markup=profile_menu())

    elif query.data == "settings":
        await query.edit_message_text("⚙️ **Настройки**", reply_markup=settings_menu())

    elif query.data == "top":
        await query.edit_message_text("🏆 **Топ игроков**\n(скоро будет)", reply_markup=back_to_menu())

    elif query.data == "help":
        await query.edit_message_text(
            "❓ **Помощь**\nЗдесь будут инструкции.",
            reply_markup=back_to_menu()
        )

    elif query.data == "change_name":
        await query.edit_message_text(
            "✏️ Введите новый ник:\n(просто отправь текст)",
            reply_markup=back_to_menu()
        )
        context.user_data['waiting_for_name'] = True

    elif query.data == "toggle_notifications":
        new_state = await db.toggle_notifications(user_id)
        await query.edit_message_text(
            f"🔔 Уведомления {'включены' if new_state else 'выключены'}",
            reply_markup=settings_menu()
        )

    elif query.data == "stats":
        await query.edit_message_text("📊 **Статистика по матчам**\n(скоро будет)", reply_markup=back_to_menu())

# ---------- ОБРАБОТЧИК ТЕКСТА (для смены ника) ----------
async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get('waiting_for_name'):
        new_name = update.message.text.strip()
        if len(new_name) > 30:
            await update.message.reply_text("❌ Слишком длинный ник (макс 30 символов)")
            return
        await db.update_display_name(update.effective_user.id, new_name)
        context.user_data['waiting_for_name'] = False
        await update.message.reply_text(f"✅ Ник изменён на: {new_name}", reply_markup=settings_menu())

# ---------- ЗАПУСК БОТА ----------
async def run_bot():
    await db.connect()
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("profile", profile))
    app.add_handler(CommandHandler("settings", settings))
    app.add_handler(CommandHandler("top", top))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))
    print("🤖 Бот запущен и готов к работе!")
    await app.run_polling()

# ---------- FLASK ДЛЯ RENDER ----------
flask_app = Flask(__name__)

@flask_app.route('/')
def home():
    return "✅ DM-бот работает!"

def run_flask():
    port = int(os.environ.get('PORT', 5000))
    flask_app.run(host='0.0.0.0', port=port)

# ---------- ГЛАВНЫЙ ЗАПУСК ----------
if __name__ == "__main__":
    import sys
    
    # Если передан аргумент --local, запускаем без Flask
    if '--local' in sys.argv:
        print("🚀 Локальный запуск без Flask")
        asyncio.run(run_bot())
    else:
        # Для Render — Flask в фоновом потоке
        print("🚀 Запуск с Flask для Render")
        threading.Thread(target=run_flask).start()
        asyncio.run(run_bot())
