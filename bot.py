from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler
import requests
from bs4 import BeautifulSoup

# مراحل گفتگو
ASK_NAME = 1

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("سلام! 👋 خوش اومدی\nلطفاً یک پیام بده (مثلاً 'سلام')")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().lower()

    if text == "سلام":
        await update.message.reply_text("سلام 🌹 لطفاً اسم دلخواهتان را وارد کنید تا معنی آن را بگویم.")
        return ASK_NAME
    else:
        await update.message.reply_text("لطفاً اول سلام کنید تا شروع کنیم 🙂")

async def ask_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = update.message.text.strip()

    try:
        # آدرس صفحه اسم در دیتابیس
        url = f"https://www.namniko.com/name/{name}"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, "html.parser")

            # پیدا کردن متن معنی اسم (بر اساس ساختار سایت)
            meaning_tag = soup.find("div", {"class": "nameMean"})
            if meaning_tag:
                meaning = meaning_tag.get_text(strip=True)
            else:
                meaning = "متأسفم 😔 نتونستم معنی این اسم رو در دیتابیس پیدا کنم."
        else:
            meaning = "مشکلی در اتصال به دیتابیس پیش اومده."

    except Exception as e:
        meaning = f"خطا در گرفتن اطلاعات از دیتابیس: {e}"

    await update.message.reply_text(f"معنی اسم {name} 👉 {meaning}")
    return ConversationHandler.END

def main():
    # توکن ربات (از BotFather بگیر)
    TOKEN = "YOUR_BOT_TOKEN"

    app = Application.builder().token(TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)],
        states={
            ASK_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, ask_name)]
        },
        fallbacks=[CommandHandler("start", start)]
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv_handler)

    print("ربات در حال اجراست...")
    app.run_polling()

if __name__ == "__main__":
    main()
