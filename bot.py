import asyncio, os, threading
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ChatJoinRequestHandler, ContextTypes, filters

BOT_TOKEN = os.environ.get("BOT_TOKEN")
DELETE_AFTER = 5 * 60 * 60

app_web = Flask(__name__)
@app_web.route("/")
def home():
    return "Bot চলছে! 🤖"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app_web.run(host="0.0.0.0", port=port)

WELCOME_TEXT = """
🎉 WELCOME TO THE GROUP 🎉

হ্যালো {name}, গ্রুপে স্বাগতম! 🙏
नमस्ते {name}, ग्रुप में स्वागत है! 🙏

📌 গ্রুপের নিয়ম / ग्रुप के नियम -

১. গ্রুপে কোনো লিংক পাঠানো যাবে না।
१. ग्रुप में कोई लिंक नहीं भेज सकते।

২. সব মেসেজ, ছবি, ভিডিও ঠিক ৫ ঘণ্টা পরে অটো ডিলিট হয়ে যাবে।
२. सभी मैसेज, फोटो, वीडियो ठीक ५ घंटे बाद ऑटो डिलीट हो जाएंगे।

৩. সবাই সবার সাথে ভালো ব্যবহার করবে।
३. सभी एक दूसरे से अच्छा व्यवहार करेंगे।
"""

async def welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for member in update.message.new_chat_members:
        text = WELCOME_TEXT.format(name=member.first_name)
        await update.message.reply_text(text)

async def auto_accept(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.chat_join_request.approve()

async def handle_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return
    msg = update.message
    text = msg.text or msg.caption or ""
    if "http://" in text or "https://" in text or "t.me/" in text or "www." in text:
        try:
            await context.bot.delete_message(chat_id=msg.chat_id, message_id=msg.message_id)
            warn = await context.bot.send_message(chat_id=msg.chat_id, text="লিংক পাঠানো যাবে না! / लिंक भेजना मना है! ❌")
            await asyncio.sleep(10)
            await context.bot.delete_message(chat_id=msg.chat_id, message_id=warn.message_id)
        except:
            pass
        return
    chat_id = msg.chat_id
    msg_id = msg.message_id
    await asyncio.sleep(DELETE_AFTER)
    try:
        await context.bot.delete_message(chat_id=chat_id, message_id=msg_id)
    except:
        pass

if __name__ == "__main__":
    threading.Thread(target=run_web, daemon=True).start()
    asyncio.set_event_loop(asyncio.new_event_loop())
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome))
    app.add_handler(ChatJoinRequestHandler(auto_accept))
    app.add_handler(MessageHandler(filters.ALL, handle_msg))
    print("Bot চলছে...")
    app.run_polling()
