import logging
from telegram import Update, ChatPermissions
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from datetime import datetime, timedelta

# توکن ربات تو اینجا قرار گرفته
TOKEN = "8384125846:AAHOK3ciHI8XNBMvFIVP30KFcobyAMIO9p4"

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

logger = logging.getLogger(__name__)

# دیکشنری برای شمارش سلام‌ها و کلمات تو گروه
hello_count = {}
hello_reset_time = datetime.now() + timedelta(hours=1)

def reset_hello_count():
    global hello_count, hello_reset_time
    hello_count = {}
    hello_reset_time = datetime.now() + timedelta(hours=1)

# دیکشنری برای شمارش کلمات تف و مشابه
toof_count = {}
toof_reset_time = datetime.now() + timedelta(hours=3)

def reset_toof_count():
    global toof_count, toof_reset_time
    toof_count = {}
    toof_reset_time = datetime.now() + timedelta(hours=3)

# دیکشنری شمارش فحش‌ها
swear_count = {}
swear_reset_time = datetime.now() + timedelta(hours=2)

def reset_swear_count():
    global swear_count, swear_reset_time
    swear_count = {}
    swear_reset_time = datetime.now() + timedelta(hours=2)

# لیست فحش‌ها
swear_words = [
    "فحش1", "فحش2", "فحش3"  # اینجا لیست واقعی فحش‌ها رو اضافه کن
]

# شکل‌های مختلف سلام
hello_words = ["سلام", "سلامی", "سلامع", "سلامک", "سلآم", "سلوم", "سلامون", "سلاممم", "سللآم"]

# شکل‌های مختلف حالت چطوره
how_are_you_words = ["حالت چطوره", "چطوری", "چطوری؟", "چطوری؟", "حالت خوبه؟"]

# شکل‌های مختلف تف و مشابه
toof_words = ["تف", "طف", "توف", "هعی", "هعععییی", "هععی", "هعییی", "ههی", "هی", "هعععییییی"]

# شکل‌های مختلف افسوس
afsos_words = ["افسوس", "افسوسس", "افسوسسس", "افسوسسسس", "افسوسسسسس"]

# شکل‌های مختلف بشکه
bashekeh_word = "بشکه"

# سلام به ربات وقتی اضافه میشه
async def greet_group(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.new_chat_members:
        for member in update.message.new_chat_members:
            if member.is_bot and member.username == context.bot.username:
                await update.message.reply_text("دروووود بر همه مردم آریاشهر .")

# هندلر پیام‌ها
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global hello_count, hello_reset_time
    global toof_count, toof_reset_time
    global swear_count, swear_reset_time

    text = update.message.text
    user_id = update.message.from_user.id
    now = datetime.now()

    # ریست شمارنده‌ها بر اساس زمان
    if now > hello_reset_time:
        reset_hello_count()
    if now > toof_reset_time:
        reset_toof_count()
    if now > swear_reset_time:
        reset_swear_count()

    # جواب سلام
    if any(word in text for word in hello_words):
        count = hello_count.get(user_id, 0) + 1
        hello_count[user_id] = count
        if count == 1:
            await update.message.reply_text("دروووود")
        elif count == 2:
            await update.message.reply_text("اسکلی؟")
        return

    # جواب حالت چطوره
    if any(word in text for word in how_are_you_words):
        await update.message.reply_text("عالیههههه محشرهههه")
        return

    # جواب کلمات تف و مشابه
    if any(word in text for word in toof_words):
        count = toof_count.get(user_id, 0) + 1
        toof_count[user_id] = count
        if count == 1:
            await update.message.reply_text("هوووی")
        elif count == 2:
            await update.message.reply_text("نفهمی؟")
        elif count == 3:
            await update.message.reply_text("گوساله میگم نگو")
        elif count >= 4:
            # سکوت 20 دقیقه: ممنوعیت ارسال پیام به مدت 20 دقیقه
            try:
                until_date = datetime.now() + timedelta(minutes=20)
                await context.bot.restrict_chat_member(
                    chat_id=update.message.chat.id,
                    user_id=user_id,
                    permissions=ChatPermissions(can_send_messages=False),
                    until_date=until_date
                )
                await update.message.reply_text(f"{update.message.from_user.first_name} سکوت 20 دقیقه‌ای")
            except Exception as e:
                print(e)
        return

    # جواب افسوس
    if any(word in text for word in afsos_words):
        await update.message.reply_text("افسوسسسسس🤧")
        return

    # جواب بشکه
    if bashekeh_word in text:
        emojis = ["🐻", "🐄", "🪱", "🧽"]
        for emoji in emojis:
            await update.message.reply_text(emoji)
        return

    # جواب فحش (اگر کاربر ادمین نیست)
    if any(word in text for word in swear_words):
        chat_member = await context.bot.get_chat_member(update.message.chat.id, user_id)
        if not chat_member.status in ['administrator', 'creator']:
            count = swear_count.get(user_id, 0) + 1
            swear_count[user_id] = count
            if count <= 2:
                await update.message.reply_text("🤬🤬🤌🤌🧠🧠")
            elif 3 <= count <= 9:
                # سکوت 2 دقیقه
                try:
                    until_date = datetime.now() + timedelta(minutes=2)
                    await context.bot.restrict_chat_member(
                        chat_id=update.message.chat.id,
                        user_id=user_id,
                        permissions=ChatPermissions(can_send_messages=False),
                        until_date=until_date
                    )
                    await update.message.reply_text(f"{update.message.from_user.first_name} سکوت 2 دقیقه‌ای")
                except Exception as e:
                    print(e)
            elif count >= 10:
                await update.message.reply_text("تنظیم لقب شتر")
            return

    # جواب شب بخیر
    if "شب بخیر" in text or "شبخیر" in text or "شبخوب" in text:
        chat_member = await context.bot.get_chat_member(update.message.chat.id, user_id)
        if chat_member.status in ['administrator', 'creator']:
            await update.message.reply_text("شب خوش ❤️")
        else:
            await update.message.reply_text("خوش اومدی")
        return

async def main():
    application = ApplicationBuilder().token(TOKEN).build()

    application.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, greet_group))
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))

    print("بات شروع به کار کرد...")
    await application.run_polling()

if __name__ == '__main__':
    import asyncio
    asyncio.run(main())