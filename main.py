
import os
import logging
from datetime import datetime, timezone

from telegram import (
    Update,
    ReplyKeyboardMarkup,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

TOKEN = os.environ["BOT_TOKEN"]
RENDER_URL = os.environ["RENDER_EXTERNAL_URL"].rstrip("/")
WEBHOOK_PATH = os.environ["WEBHOOK_PATH"]
WEBHOOK_TOKEN = os.environ["WEBHOOK_TOKEN"]

MENU = ReplyKeyboardMarkup(
    [
        ["📚 Daily Lessons", "💡 Learn Topics"],
        ["🧠 Quick Quiz", "ℹ️ About Us"],
    ],
    resize_keyboard=True
)

LESSONS = [
    (
        "📘 Lesson 1: What is learning?\n\n"
        "Learning is the process of gaining knowledge, "
        "skills and understanding through study and experience.\n\n"
        "Consistent learning helps improve knowledge over time."
    ),
    (
        "📘 Lesson 2: Effective study habits\n\n"
        "1. Set clear learning goals.\n"
        "2. Study in short focused sessions.\n"
        "3. Review what you learn.\n"
        "4. Practice regularly.\n\n"
        "Consistency is an important part of learning."
    ),
    (
        "📘 Lesson 3: Critical thinking\n\n"
        "Critical thinking means examining information "
        "carefully before accepting a conclusion.\n\n"
        "Ask questions, compare information and look "
        "for reliable evidence."
    ),
]

TOPICS = {
    "Technology": "Technology explores tools, systems and innovations that help solve problems.",
    "Science": "Science studies the natural world through observation, experiments and evidence.",
    "Business": "Business education covers entrepreneurship, management and basic financial concepts.",
    "General Knowledge": "General knowledge helps you understand people, places, history and the world around you."
}

QUIZ_QUESTION = (
    "🧠 QUICK QUIZ\n\n"
    "Which of these is an example of critical thinking?"
)

QUIZ_OPTIONS = [
    "Accepting every claim",
    "Examining evidence before deciding",
    "Ignoring different opinions",
    "Guessing without checking"
]

CORRECT_ANSWER = 1


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "👋 Welcome to LearnPoint!\n\n"
        "Explore educational resources, discover new topics "
        "and improve your knowledge through simple lessons.\n\n"
        "Choose an option below to get started."
    )
    await update.message.reply_text(text, reply_markup=MENU)


async def daily_lessons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    day = datetime.now(timezone.utc).timetuple().tm_yday
    lesson = LESSONS[(day - 1) % len(LESSONS)]

    await update.message.reply_text(
        lesson,
        reply_markup=MENU
    )


async def learn_topics(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton(name, callback_data=f"topic:{name}")]
        for name in TOPICS
    ]

    await update.message.reply_text(
        "💡 Choose a topic to explore:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def topic_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    topic = query.data.split(":", 1)[1]
    description = TOPICS.get(topic)

    if description:
        await query.edit_message_text(
            f"📚 {topic}\n\n{description}"
        )


async def quick_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton(option, callback_data=f"quiz:{i}")]
        for i, option in enumerate(QUIZ_OPTIONS)
    ]

    await update.message.reply_text(
        QUIZ_QUESTION,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def quiz_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    answer = int(query.data.split(":")[1])

    if answer == CORRECT_ANSWER:
        result = "✅ Correct! Examining evidence before deciding is critical thinking."
    else:
        result = (
            "❌ Not quite!\n\n"
            "The correct answer is: "
            "Examining evidence before deciding."
        )

    await query.edit_message_text(
        result + "\n\nKeep learning with LearnPoint!"
    )


async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "ℹ️ About LearnPoint\n\n"
        "LearnPoint provides simple educational lessons, "
        "general knowledge and interactive quizzes.\n\n"
        "Our goal is to make learning accessible and enjoyable.",
        reply_markup=MENU
    )


async def menu_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text == "📚 Daily Lessons":
        await daily_lessons(update, context)

    elif text == "💡 Learn Topics":
        await learn_topics(update, context)

    elif text == "🧠 Quick Quiz":
        await quick_quiz(update, context)

    elif text == "ℹ️ About Us":
        await about(update, context)

    else:
        await update.message.reply_text(
            "Please choose an option from the menu.",
            reply_markup=MENU
        )


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(topic_callback, pattern=r"^topic:"))
    app.add_handler(CallbackQueryHandler(quiz_callback, pattern=r"^quiz:"))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, menu_handler)
    )

    app.run_webhook(
        listen="0.0.0.0",
        port=int(os.environ.get("PORT", 10000)),
        url_path=WEBHOOK_PATH,
        webhook_url=f"{RENDER_URL}/{WEBHOOK_PATH}",
        secret_token=WEBHOOK_TOKEN,
        allowed_updates=Update.ALL_TYPES,
    )


if __name__ == "__main__":
    main()
