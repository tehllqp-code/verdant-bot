import os
import time
import threading
from flask import Flask
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# ==========================
# НАСТРОЙКИ
# ==========================

TOKEN = os.environ.get("TELEGRAM_TOKEN")

if not TOKEN:
    raise ValueError("переменная TELEGRAM_TOKEN не найдена!")

GROUP_ID = -5468662218

bot = telebot.TeleBot(TOKEN)

# Защита от спама
last_message = {}

# ==========================
# FLASK ДЛЯ RENDER
# ==========================

app = Flask(__name__)

@app.route("/")
def home():
    return "Telegram Bot работает!", 200

@app.route("/health")
def health():
    return "OK", 200

# ==========================
# КОМАНДА /start
# ==========================

@bot.message_handler(commands=["start"])
def start(message):
    bot.send_message(
        message.chat.id,
        "👋 здравствуйте!\n\n"
        "напишите сообщение, и оно будет отправлено в группу"
    )

# ==========================
# КОМАНДА /channel
# ==========================

@bot.message_handler(commands=["channel"])
def channel(message):
    markup = InlineKeyboardMarkup()

    markup.add(
        InlineKeyboardButton(
            "перейти в канал",
            url="https://t.me/verdantcyberclub"
        )
    )

    bot.send_message(
        message.chat.id,
        "наш официальный канал:",
        reply_markup=markup
    )

# ==========================
# ВСЕ СООБЩЕНИЯ
# ==========================

@bot.message_handler(func=lambda message: True)
def handle_message(message):

    # Принимаем только текст
    if message.content_type != "text":
        bot.reply_to(
            message,
            "пока можно отправлять только текстовые сообщения"
        )
        return

    user_id = message.from_user.id
    now = time.time()

    # Защита от спама
    if user_id in last_message:
        if now - last_message[user_id] < 60:
            bot.reply_to(
                message,
                "подождите 1 минуту перед отправкой следующего сообщения"
            )
            return

    last_message[user_id] = now

    username = message.from_user.username
    first_name = message.from_user.first_name or ""
    last_name = message.from_user.last_name or ""

    text = f"""
📨 новое сообщение

👤 имя: {first_name} {last_name}
🔗 username: @{username if username else "нет"}
🆔 ID: {user_id}

💬 Сообщение:

{message.text}
"""

    try:

        bot.send_message(GROUP_ID, text)

        bot.reply_to(
            message,
            "ваше сообщение успешно отправлено!"
        )

    except Exception as e:

        print("Ошибка:", e)

        bot.reply_to(
            message,
            "не удалось отправить сообщение."
        )

# ==========================
# АВТОПЕРЕЗАПУСК БОТА
# ==========================

def run_bot():

    while True:

        try:

            print("🤖 бот запущен")

            bot.infinity_polling(
                skip_pending=True,
                timeout=30,
                long_polling_timeout=30
            )

        except Exception as e:

            print("ошибка polling:", e)

            time.sleep(5)

# ==========================
# ЗАПУСК
# ==========================

if __name__ == "__main__":

    bot_thread = threading.Thread(target=run_bot)
    bot_thread.daemon = True
    bot_thread.start()

    port = int(os.environ.get("PORT", 5000))

    app.run(
        host="0.0.0.0",
        port=port
    )
