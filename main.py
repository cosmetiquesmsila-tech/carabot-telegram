import os
import asyncio
import threading
import urllib.parse
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

app = Flask(__name__)
@app.route('/')
def home():
    return "Bot is running!"

def run_web():
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))

TOKEN = os.environ.get("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("مرحبا بيك ❤️\n\nابعثيلي واش تحبي نرسملك، مثلا:\nبنت لابسة قفطان جزائري\nقطة صغيرة\nلوغو لمحل مكياج")

async def generate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    await update.message.reply_text("راني نرسم في: " + text + " ... استناي شوية 🎨")
    prompt = urllib.parse.quote(text)
    url = f"https://image.pollinations.ai/prompt/{prompt}?width=1024&height=1024&nologo=true"
    await update.message.reply_photo(photo=url, caption="هاهي صورتك ❤️\n" + text)

def main():
    threading.Thread(target=run_web, daemon=True).start()
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    app_bot = ApplicationBuilder().token(TOKEN).build()
    app_bot.add_handler(CommandHandler("start", start))
    app_bot.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, generate))
    print("Bot is running...")
    app_bot.run_polling()

if __name__ == "__main__":
    main()
