import collections
if not hasattr(collections, 'MutableMapping'):
    import collections.abc
    collections.MutableMapping = collections.abc.MutableMapping
    collections.Mapping = collections.abc.Mapping
    collections.Callable = collections.abc.Callable

import telebot
from telebot import types
import os
from flask import Flask
from threading import Thread

# --- إعداد الخادم الوهمي للإبقاء حياً (Keep Alive) ---
app = Flask('')

@app.route('/')
def home():
    return "I am alive!"

def run():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run)
    t.start()

# --- الإعدادات (استبدل النص التالي بتوكن البوت الجديد من @BotFather) ---
API_TOKEN = "ضع_التوكن_الجديد_هنا"
ADMIN_ID = 6671521979
CHANNELS = ['@BB_VBN', '@VPN_Dzz']

bot = telebot.TeleBot(API_TOKEN)
user_steps = {}
user_requests = {}


def is_subscribed(user_id):
    if user_id == ADMIN_ID:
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


def send_sub_prompt(chat_id):
    markup = types.InlineKeyboardMarkup()
    for chan in CHANNELS:
        clean_chan = chan.replace('@', '')
        markup.add(
            types.InlineKeyboardButton(
                f"📢 اشترك في {chan}",
                url=f"https://t.me/{clean_chan}"
            )
        )
    markup.add(
        types.InlineKeyboardButton("✅ تم الاشتراك", callback_data="check_sub")
    )
    bot.send_message(
        chat_id,
        "⚠️ يجب الاشتراك في القنوات أولاً ثم الضغط على زر (تم الاشتراك):",
        reply_markup=markup
    )


@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    user_steps.pop(user_id, None)

    if is_subscribed(user_id):
        bot.send_message(
            message.chat.id,
            "💎 مرحباً بك في منصة الاستثمار الرقمي\n\n"
            "اختر من الخانات السفلية للبدء أو أرسل استفسارك مباشرة:",
            reply_markup=main_keyboard()
        )
    else:
        send_sub_prompt(message.chat.id)


@bot.callback_query_handler(func=lambda call: call.data == "check_sub")
def check_sub(call):
    user_id = call.from_user.id
    if is_subscribed(user_id):
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except Exception:
            pass
        bot.send_message(
            call.message.chat.id,
            "✅ تم التحقق بنجاح! أهلاً بك في قسم الاستثمار:",
            reply_markup=main_keyboard()
        )
    else:
        bot.answer_callback_query(
            call.id,
            "❌ لم تشترك في جميع القنوات بعد!",
            show
