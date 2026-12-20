import logging
import os
import time
from threading import Thread

import telebot
from flask import Flask
from telebot import types

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)


@app.route('/')
def home():
    return "I am alive!"


def run():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port, use_reloader=False)


def keep_alive():
    Thread(target=run, daemon=True).start()


# --- الإعدادات ---
API_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
if not API_TOKEN:
    raise RuntimeError("Set the TELEGRAM_BOT_TOKEN environment variable before starting the bot.")

ADMIN_ID = 6671521979
CHANNELS = []

bot = telebot.TeleBot(API_TOKEN)
user_steps = {}
user_requests = {}


def is_subscribed(user_id):
    if user_id == ADMIN_ID or not CHANNELS:
        return True
    for channel in CHANNELS:
        try:
            status = bot.get_chat_member(channel, user_id).status
            if status not in ['creator', 'administrator', 'member']:
                return False
        except Exception:
            return False
    return True


def main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row('📊 استثمار جديد', '💼 باقات الاستثمار')
    markup.row('📈 متابعة طلباتي', 'ℹ️ الشروط والمخاطر')
    return markup


@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    user_steps.pop(user_id, None)
    bot.send_message(
        message.chat.id,
        "💎 مرحباً بك في منصة الاستثمار الرقمي\n\n"
        "اختر من الخانات السفلية للبدء:",
        reply_markup=main_keyboard()
    )


@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    user_id = message.from_user.id
    text = (message.text or "").strip()

    if user_steps.get(user_id) == "waiting_details":
        user_steps.pop(user_id, None)
        user_requests[user_id] = text
        bot.send_message(
            message.chat.id,
            f"✅ تم تسجيل طلب الاستثمار:\n\n{text}\n\n📌 الحالة: قيد المراجعة.",
            reply_markup=main_keyboard()
        )
        if ADMIN_ID and user_id != ADMIN_ID:
            try:
                bot.send_message(ADMIN_ID, f"📥 طلب جديد من {user_id}:\n\n{text}")
            except Exception:
                pass
        return

    if text == '📊 استثمار جديد':
        user_steps[user_id] = "waiting_details"
        bot.send_message(
            message.chat.id,
            "✍️ أرسل تفاصيل الاستثمار الآن (الباقة، المبلغ، المدة):",
            reply_markup=main_keyboard()
        )
    elif text == '💼 باقات الاستثمار':
        bot.send_message(
            message.chat.id,
            "💼 الباقات الاستثمارية:\n"
            "1️⃣ التمهيدية: حد دخول مناسب ومتابعة دورية.\n"
            "2️⃣ المتوسطة: فترة أطول وتنويع أوسع.\n"
            "3️⃣ المتقدمة: تُصمم حسب رأس المال والهدف.",
            reply_markup=main_keyboard()
        )
    elif text == '📈 متابعة طلباتي':
        last_req = user_requests.get(user_id)
        msg = f"📈 آخر طلب لك:\n\n{last_req}" if last_req else "📈 لا توجد طلبات مسجلة حالياً."
        bot.send_message(message.chat.id, msg, reply_markup=main_keyboard())
    elif text == 'ℹ️ الشروط والمخاطر':
        bot.send_message(
            message.chat.id,
            "ℹ️ الشروط والمخاطر:\n"
            "• الاستثمار يخضع لتقلبات السوق ولا توجد عوائد مضمونة.\n"
            "• قسّم رأس مالك ولا تستثمر أموالاً تحتاجها فوراً.",
            reply_markup=main_keyboard()
        )
    else:
        bot.send_message(
            message.chat.id,
            "استخدم الأزرار السفلية للتنقل:",
            reply_markup=main_keyboard()
        )


if __name__ == "__main__":
    keep_alive()
    logger.info("بوت الاستثمار يعمل الآن...")
    while True:
        try:
            bot.infinity_polling(none_stop=True, interval=0, timeout=20)
        except KeyboardInterrupt:
            logger.info("تم إيقاف البوت.")
            break
        except Exception:
            logger.exception("توقف polling بشكل غير متوقع؛ ستتم إعادة المحاولة بعد 5 ثوانٍ.")
            time.sleep(5)
