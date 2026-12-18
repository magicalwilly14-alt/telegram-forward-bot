import os
import json
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("BOT_TOKEN")
GROUP_ID = int(os.getenv("GROUP_ID"))

DB_FILE = "topics.json"

def load_topics():
    try:
        with open(DB_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_topics(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f)

topics = load_topics()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await update.message.reply_text(
        f"سلام {user.first_name}!\nپیامت رو بفرست تا به تاپیک اختصاصی خودت منتقل بشه."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    key = str(user.id)

    if key not in topics:
        topic = await context.bot.create_forum_topic(
            chat_id=GROUP_ID,
            name=f"{user.first_name} | {user.id}"
        )
        topics[key] = topic.message_thread_id
        save_topics(topics)

    await context.bot.forward_message(
        chat_id=GROUP_ID,
        from_chat_id=update.effective_chat.id,
        message_id=update.message.message_id,
        message_thread_id=topics[key]
    )

async def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle_message))

    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())



