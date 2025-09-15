# ===================================================================
# স্বয়ংক্রিয়ভাবে লাইব্রেরি ইনস্টল করার কোড
# ===================================================================
import sys
import subprocess
import logging

# প্রয়োজনীয় লাইব্রেরিগুলো চেক ও ইনস্টল করা
try:
    from telegram.ext import Application
    import requests
except ImportError:
    print("প্রয়োজনীয় লাইব্রেরি ইনস্টল করা হচ্ছে (python-telegram-bot, requests)...")
    try:
        # requests লাইব্রেরি যোগ করা হয়েছে ইমেজ আপলোডের জন্য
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
# !!! আপনার টেলিগ্রাম বট টোকেন এখানে দিন !!!
BOT_TOKEN = "8118180109:AAFJwT4FsoalS62tBIbSivD84SFBHIWzAuE" # আপনার আসল টোকেন দিয়ে এটি পরিবর্তন করুন

# Conversation Handler State
UPLOAD_PHOTO = range(1)

# --- মূল ফাংশন ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """বট শুরু করার কমান্ড। ইউজারকে ছবি পাঠাতে বলে।"""
    user = update.effective_user
    await update.message.reply_text(
        f"👋 হ্যালো {user.first_name}!\n\n"
        "আমি আপনার ছবি আপলোড করে একটি পাবলিক লিংক তৈরি করে দিতে পারি।\n\n"
        "অনুগ্রহ করে আমাকে আপনার ছবিটি পাঠান।\n\n"
        "প্রক্রিয়াটি বাতিল করতে /cancel লিখুন।"
    )
    # পরবর্তী ধাপের জন্য অপেক্ষা করা
    return UPLOAD_PHOTO

async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """ইউজারের পাঠানো ছবি গ্রহণ করে এবং আপলোড করে।"""
    await update.message.reply_text("⏳ ছবিটি আপলোড করা হচ্ছে, অনুগ্রহ করে অপেক্ষা করুন...")

    try:
        # ইউজারের পাঠানো ছবির সর্বোচ্চ রেজোলিউশনটি নেওয়া হলো
        photo_file = await update.message.photo[-1].get_file()

        # টেলিগ্রাম সার্ভার থেকে ছবিটি বাইট হিসেবে ডাউনলোড করা
        file_bytes = await photo_file.download_as_bytearray()

        # postimages.org-এ আপলোড করার জন্য প্রস্তুত করা
        upload_url = "https://api.postimages.org/1/upload"
        
        # postimages.org এর জন্য একটি সেশন কী দরকার হতে পারে, তবে অনেক ক্ষেত্রে ছাড়াও কাজ করে
        # আমরা ফাইলটিকে 'file' হিসেবে পাঠাবো
        files = {'file': ('image.jpg', file_bytes, 'image/jpeg')}
        
        # এখানে একটি স্যাম্পল কী ব্যবহার করা হয়েছে, এটি সাধারণত কাজ করে
        # প্রয়োজন হলে postimages.org থেকে নিজের কী নিতে পারেন
        payload = {'token': '610e3362a1c028886326e95f1345f782c5780f2d'}

        # POST রিকোয়েস্ট পাঠানো
        response = requests.post(upload_url, data=payload, files=files)
        response.raise_for_status()  # কোনো HTTP error থাকলে exception দেখাবে

        result = response.json()

        # ফলাফল চেক করা
        if result.get("status") == "OK":
            image_url = result["data"]["url"]
            await update.message.reply_text(
                f"✅ ছবি সফলভাবে আপলোড হয়েছে!\n\n"
                f"🔗 আপনার লিংক:\n{image_url}"
            )
        else:
            error_message = result.get("error", {}).get("message", "অজানা সমস্যা")
            await update.message.reply_text(f"❌ আপলোড ব্যর্থ হয়েছে: {error_message}")

    except requests.exceptions.RequestException as e:
        logger.error(f"নেটওয়ার্ক সমস্যা: {e}")
        await update.message.reply_text("❌ আপলোড করার সময় একটি নেটওয়ার্ক সমস্যা হয়েছে।")
    except Exception as e:
        logger.error(f"ছবি আপলোড করতে عمومی সমস্যা: {e}")
        await update.message.reply_text("❌ দুঃখিত, ছবিটি আপলোড করার সময় একটি অপ্রত্যাশিত সমস্যা হয়েছে।")

    # কথোপকথন শেষ করা
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """কথোপকথন বাতিল করে।"""
    await update.message.reply_text("প্রক্রিয়াটি বাতিল করা হয়েছে। আবার শুরু করতে /start লিখুন।")
    return ConversationHandler.END


# --- বট চালু করার ফাংশন ---
def main() -> None:
    """বটটি চালু এবং রান করে।"""
    # Application তৈরি করা
    app = Application.builder().token(BOT_TOKEN).build()

    # Conversation Handler তৈরি করা
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start), CommandHandler("upload", start)],
        states={
            UPLOAD_PHOTO: [MessageHandler(filters.PHOTO, photo_handler)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    # Handler যোগ করা
    app.add_handler(conv_handler)
    
    print("🤖 বট চালু হচ্ছে...")
    # বটটি চালু করা
    app.run_polling()


if __name__ == "__main__":
    main()