import logging
import sqlite3
import os
import jdatetime
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("TOKEN")

logging.basicConfig(level=logging.INFO)

# دیتابیس
conn = sqlite3.connect("diary.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    date TEXT,
    text TEXT
)
""")
conn.commit()


def get_today():
    return str(jdatetime.date.today())


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "سلام 👋\nیادداشت‌هات رو بفرست تا برات ذخیره کنم."
    )


async def save_note(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    text = update.message.text
    date = get_today()

    cursor.execute(
        "INSERT INTO notes (user_id, date, text) VALUES (?, ?, ?)",
        (user_id, date, text)
    )
    conn.commit()

    await update.message.reply_text("✅ ذخیره شد برای تاریخ: " + date)


async def show_today(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    date = get_today()

    cursor.execute(
        "SELECT text FROM notes WHERE user_id=? AND date=?",
        (user_id, date)
    )
    rows = cursor.fetchall()

    if not rows:
        await update.message.reply_text("برای امروز چیزی نداری.")
        return

    msg = "📅 یادداشت‌های امروز:\n\n"
    for r in rows:
        msg += "• " + r[0] + "\n"

    await update.message.reply_text(msg)


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("today", show_today))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, save_note))

    app.run_polling()


if __name__ == "__main__":
    main()
