import os, asyncio, threading, io, requests, base64, random
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

app = Flask(__name__)
@app.route('/')
def home(): return "Bot is running!"
def run_web(): app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))

TOKEN = os.environ.get("BOT_TOKEN")
HF_TOKEN = os.environ.get("HF_TOKEN")
HEADERS = {"Authorization": f"Bearer {HF_TOKEN}"}

TEXT_URL = "https://api-inference.huggingface.co/models/Lykon/dreamshaper-8"
EDIT_URL = "https://api-inference.huggingface.co/models/Lykon/dreamshaper-8"

def main_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎨 توليد صورة", callback_data="gen")],
        [InlineKeyboardButton("✏️ تعديل صورة", callback_data="edit")],
        [InlineKeyboardButton("🎲 صورة عشوائية", callback_data="random")],
        [InlineKeyboardButton("❓ مساعدة", callback_data="help")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("مرحبا بيك في بوتك ❤️🔥\n\nبوت مفتوح، بلا قيود:\n🎨 تولد أي صورة\n✏️ تعدل أي صورة\n\nخيري وش تحبي:", reply_markup=main_keyboard())

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data
    if data == "gen":
        context.user_data["mode"] = "gen"
        await q.message.reply_text("صايي، راكي في وضع التوليد 🎨\nابعثيلي وصف، مثلا:\nبنت لابسة فستان أحمر، إضاءة سينمائية")
    elif data == "edit":
        context.user_data["mode"] = "edit"
        await q.message.reply_text("صايي، راكي في وضع التعديل ✏️\n\nابعثيلي صورة، واكتبي معاها في التعليق واش تحبي نبدل، مثلا:\nديرها ستايل أنمي\nبدل الخلفية لشاطئ\nديرها رسم زيتي")
    elif data == "random":
        ideas = ["بنت جزائرية لابسة قفطان أحمر، جلسة تصوير فخمة","قطة لطيفة لابسة نظارات شمسية، ستايل كرتوني","قصر في الصحراء وقت الغروب، سينمائي","بنت بشعر طويل، ستايل أنمي، خلفية وردية","سيارة فاخرة في شوارع الجزائر ليلا"]
        prompt = random.choice(ideas)
        await q.message.reply_text(f"راني نرسم فكرة عشوائية: {prompt} 🎲")
        await do_generate(q.message, prompt)
    elif data == "help":
        await q.message.reply_text("كيفاش تستعمليه؟ ❓\n\n🎨 توليد: اكتبي أي وصف، والبوت يرسمهولك\n✏️ تعديل: ابعثي صورة + اكتبي في التعليق واش تحبي نبدل\n\nمثال للتعديل:\n- ديرها أنمي\n- بدل الخلفية\n- خليها أبيض وأسود\n\nمفتوح، تقدري تجربي قد ما تحبي 🔥", reply_markup=main_keyboard())

async def do_generate(message, prompt):
    try:
        r = requests.post(TEXT_URL, headers=HEADERS, json={"inputs": prompt}, timeout=180)
        if r.status_code != 200:
            await message.reply_text("الموديل راهو يرقد، عاودي بعد 1 دقيقة ⏳", reply_markup=main_keyboard())
            return
        bio = io.BytesIO(r.content)
        bio.name = "image.jpg"
        await message.reply_photo(photo=bio, caption=f"هاهي ❤️\n{prompt}", reply_markup=main_keyboard())
    except:
        await message.reply_text("صرا مشكل، عاودي جربي", reply_markup=main_keyboard())

async def do_edit(message, caption):
    try:
        photo = message.photo[-1]
        file = await photo.get_file()
        img_bytes = await file.download_as_bytearray()
        img_b64 = base64.b64encode(bytes(img_bytes)).decode()
        payload = {"inputs": caption, "image": img_b64}
        r = requests.post(EDIT_URL, headers=HEADERS, json=payload, timeout=180)
        if r.status_code != 200:
            await message.reply_text("موديل التعديل راهو يرقد، عاودي بعد 1 دقيقة ⏳", reply_markup=main_keyboard())
            return
        bio = io.BytesIO(r.content)
        bio.name = "edited.jpg"
        await message.reply_photo(photo=bio, caption="هاهي صورتك بعد التعديل ❤️✨", reply_markup=main_keyboard())
    except:
        await message.reply_text("صرا مشكل في التعديل، عاودي جربي", reply_markup=main_keyboard())

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    await update.message.reply_text(f"راني نرسم: {text} ... 🎨")
    await do_generate(update.message, text)

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    caption = update.message.caption or "make it anime style"
    await update.message.reply_text(f"راني نعدل صورتك: {caption} ... ✨")
    await do_edit(update.message, caption)

def main():
    threading.Thread(target=run_web, daemon=True).start()
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    app_bot = ApplicationBuilder().token(TOKEN).build()
    app_bot.add_handler(CommandHandler("start", start))
    app_bot.add_handler(CallbackQueryHandler(button_handler))
    app_bot.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app_bot.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app_bot.run_polling()

if __name__ == "__main__":
    main()
