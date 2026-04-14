import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = os.getenv("TOKEN")

# تخزين الحالات
running = set()
stats = {}

# ---------------- لوحة الأزرار ----------------
def menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("▶️ تشغيل", callback_data="start"),
         InlineKeyboardButton("⛔ إيقاف", callback_data="stop")],

        [InlineKeyboardButton("📊 إحصائيات", callback_data="stats")]
    ])

# ---------------- /start ----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    stats[user_id] = 0

    await update.message.reply_text(
        "🔥 لوحة التحكم جاهزة",
        reply_markup=menu()
    )

# ---------------- الأزرار ----------------
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    if user_id not in stats:
        stats[user_id] = 0

    # تشغيل
    if query.data == "start":
        running.add(user_id)
        await query.edit_message_text("🟢 البوت يعمل الآن", reply_markup=menu())

    # إيقاف
    elif query.data == "stop":
        running.discard(user_id)
        await query.edit_message_text("🔴 تم الإيقاف", reply_markup=menu())

    # إحصائيات
    elif query.data == "stats":
        await query.message.reply_text(
            f"📊 الإحصائيات:\nعدد العمليات: {stats[user_id]}"
        )

# ---------------- مثال عمل خلفي ----------------
async def background_task(context: ContextTypes.DEFAULT_TYPE):
    for user_id in list(running):
        stats[user_id] += 1

# ---------------- تشغيل البوت ----------------
app = Application.builder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(buttons))

print("Bot running...")
app.run_polling()
