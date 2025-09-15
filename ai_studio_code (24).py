# bot.py

# ===================================================================
# স্বয়ংক্রিয়ভাবে লাইব্রেরি ইনস্টল করার কোড
# ===================================================================
import sys
import subprocess
import logging
import os  # os লাইব্রেরি ইম্পোর্ট করা হয়েছে

# প্রয়োজনীয় লাইব্রেরিগুলো চেক ও ইনস্টল করা
try:
    from telegram.ext import Application
    import requests
except ImportError:
    print("প্রয়োজনীয় লাইব্রেরি ইনস্টল করা হচ্ছে (python-telegram-bot, requests)...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "python-telegram-bot", "requests"])
    except Exception as e:
        print(f"লাইব্রেরি ইনস্টল করতে সমস্যা হয়েছে: {e}")
        exit()

from telegram import Update
from telegram.ext import (
    Application, CommandHandler, ContextTypes, ConversationHandler,
    MessageHandler, filters
)
import requests

# ===================================================================
# মূল বট কোড শুরু
# ===================================================================

# লগিং চালু করা
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# --- কনফিগারেশন ---
# এনভায়রনমেন্ট ভ্যারিয়েবল থেকে টোকেন লোড করা হচ্ছে
BOT_TOKEN = os.environ.get("8118180109:AAFJwT4FsoalS62tBIbSivD84SFBHIWzAuE")

# টোকেন পাওয়া না গেলে বট বন্ধ হয়ে যাবে
if not BOT_TOKEN:
    logger.error("!!! BOT_TOKEN খুঁজে পাওয়া যায়নি! অনুগ্রহ করে এনভায়রনমেন্ট ভ্যারিয়েবল সেট করুন।")
    exit()

# Conversation Handler State
UPLOAD_PHOTO = range(1)

# --- মূল ফাংশন ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user = update.effective_user
    await update.message.reply_text(
        f"👋 হ্যালো {user.first_name}!\n\n"
        "আমি আপনার ছবি আপলোড করে একটি পাবলিক লিংক তৈরি করে দিতে পারি।\n\n"
        "অনুগ্রহ করে আমাকে আপনার ছবিটি পাঠান।\n\n"
        "প্রক্রিয়াটি বাতিল করতে /cancel লিখুন।"
    )
    return UPLOAD_PHOTO

async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("⏳ ছবিটি আপলোড করা হচ্ছে, অনুগ্রহ করে অপেক্ষা করুন...")
    try:
        photo_file = await update.message.photo[-1].get_file()
        file_bytes = await photo_file.download_as_bytearray()
        upload_url = "https://api.postimages.org/1/upload"
        files = {'file': ('image.jpg', file_bytes, 'image/jpeg')}
        payload = {'token': '610e3362a1c028886326e95f1345f782c5780f2d'}
        response = requests.post(upload_url, data=payload, files=files)
        response.raise_for_status()
        result = response.json()
        if result.get("status") == "OK":
            image_url = result["data"]["url"]
            await update.message.reply_text(f"✅ ছবি সফলভাবে আপলোড হয়েছে!\n\n🔗 আপনার লিংক:\n{image_url}")
        else:
            error_message = result.get("error", {}).get("message", "অজানা সমস্যা")
            await update.message.reply_text(f"❌ আপলোড ব্যর্থ হয়েছে: {error_message}")
    except Exception as e:
        logger.error(f"ছবি আপলোড করতে সমস্যা: {e}")
        await update.message.reply_text("❌ দুঃখিত, ছবিটি আপলোড করার সময় একটি অপ্রত্যাশিত সমস্যা হয়েছে।")
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("প্রক্রিয়াটি বাতিল করা হয়েছে। আবার শুরু করতে /start লিখুন।")
    return ConversationHandler.END

# --- বট চালু করার ফাংশন ---
def main() -> None:
    app = Application.builder().token(BOT_TOKEN).build()
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start), CommandHandler("upload", start)],
        states={UPLOAD_PHOTO: [MessageHandler(filters.PHOTO, photo_handler)]},
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    app.add_handler(conv_handler)
    print("🤖 বট চালু হচ্ছে...")
    app.run_polling()

if __name__ == "__main__":
    main()
