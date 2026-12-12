import os
import asyncio
import threading
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

app = Flask(__name__)
@app.route('/')
def home():
    return "Bot is running!"

def run_web():
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))

TOKEN = os.environ.get("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🛍️ شوفي المنتجات", callback_data="products")],
        [InlineKeyboardButton("📍 وين المحل؟", callback_data="location")],
        [InlineKeyboardButton("📞 تواصلي معانا", callback_data="contact")],
    ]
    await update.message.reply_text("مرحبا بيك في متجرنا ❤️\n\nواش تحبي تشوفي؟", reply_markup=InlineKeyboardMarkup(keyboard))

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "products":
        await query.edit_message_text("منتجاتنا:\n\n1. كريم ترطيب - 1500 دج\n2. سيروم فيتامين C - 2500 دج\n3. ماسك للوجه - 1200 دج\n\nللطلب ابعثيلنا رسالة ❤️")
    elif query.data == "location":
        await query.edit_message_text("المحل تاعنا في المسيلة 📍\n\nابعثيلنا و نبعثولك الموقع بالضبط")
    elif query.data == "contact":
        await query.edit_message_text("تواصلي معانا هنا 👇\n@carabot12_bot")

def main():
    threading.Thread(target=run_web, daemon=True).start()
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    app_bot = ApplicationBuilder().token(TOKEN).build()
    app_bot.add_handler(CommandHandler("start", start))
    app_bot.add_handler(CallbackQueryHandler(button))
    print("Bot is running...")
    app_bot.run_polling()

if __name__ == "__main__":
    main()
