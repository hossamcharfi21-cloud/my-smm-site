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

# --- الإعدادات ---
API_TOKEN = os.getenv("BOT_TOKEN", "ضع_التوكن_الجديد_هنا")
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
            show_alert=True
        )


@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    user_id = message.from_user.id
    text = (message.text or "").strip()

    if not is_subscribed(user_id):
        send_sub_prompt(message.chat.id)
        return

    # استقبال تفاصيل طلب الاستثمار خطوة بخطوة
    if user_steps.get(user_id) == "waiting_details":
        user_steps.pop(user_id, None)
        user_requests[user_id] = text

        bot.send_message(
            message.chat.id,
            "✅ تم تسجيل طلب الاستثمار بنجاح\n\n"
            f"📝 التفاصيل:\n{text}\n\n"
            "📌 الحالة: قيد المراجعة الأولية.",
            reply_markup=main_keyboard()
        )

        # إشعار للأدمن إن أردت متابعة الطلبات
        if ADMIN_ID and user_id != ADMIN_ID:
            try:
                bot.send_message(
                    ADMIN_ID,
                    f"📥 طلب استثمار جديد من المستخدم: {user_id}\n\n{text}"
                )
            except Exception:
                pass
        return

    if text == '📊 استثمار جديد':
        user_steps[user_id] = "waiting_details"
        bot.send_message(
            message.chat.id,
            "✍️ أرسل تفاصيل طلب الاستثمار الآن:\n"
            "• الباقة أو المجال\n"
            "• المبلغ المبدئي\n"
            "• المدة المستهدفة",
            reply_markup=main_keyboard()
        )

    elif text == '💼 باقات الاستثمار':
        bot.send_message(
            message.chat.id,
            "💼 الباقات الاستثمارية المتاحة:\n\n"
            "1️⃣ الباقة التمهيدية: حد دخول مناسب ومتابعة دورية.\n"
            "2️⃣ الباقة المتوسطة: فترة أطول وتنويع أوسع.\n"
            "3️⃣ الباقة المتقدمة: تُصمم حسب رأس المال والهدف.\n\n"
            "💡 للبدء اضغط على (📊 استثمار جديد).",
            reply_markup=main_keyboard()
        )

    elif text == '📈 متابعة طلباتي':
        last_req = user_requests.get(user_id)
        if last_req:
            msg = f"📈 آخر طلب مسجل لك:\n\n{last_req}\n\n📌 الحالة: قيد المراجعة."
        else:
            msg = "📈 لا توجد طلبات مسجلة لك حالياً."
        bot.send_message(message.chat.id, msg, reply_markup=main_keyboard())

    elif text == 'ℹ️ الشروط والمخاطر':
        bot.send_message(
            message.chat.id,
            "ℹ️ الشروط وتنبيه المخاطر:\n\n"
            "• الاستثمار يخضع لتقلبات السوق ولا توجد عوائد مضمونة أو خالية من الخسارة.\n"
            "• يُنصح بتقسيم رأس المال وعدم استثمار أموال تحتاجها بشكل عاجل.\n"
            "• لا تشارك أي بيانات سرية أو كلمات مرور.",
            reply_markup=main_keyboard()
        )

    else:
        bot.send_message(
            message.chat.id,
            "تم استلام رسالتك. استخدم الأزرار السفلية للتنقل بين أقسام الاستثمار:",
            reply_markup=main_keyboard()
        )


if __name__ == "__main__":
    keep_alive()
    print("بوت الاستثمار يعمل الآن...")
    bot.infinity_polling(none_stop=True)
