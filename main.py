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

# -----------------------------
# LOGGING
# -----------------------------

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

logger = logging.getLogger(__name__)

# -----------------------------
# BOT CONFIGURATION
# -----------------------------

TOKEN = os.environ.get("BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("BOT_TOKEN environment variable is missing.")

# -----------------------------
# MAIN MENU
# -----------------------------

MENU = ReplyKeyboardMarkup(
    [
        ["📚 Daily Lessons", "💡 Learn Topics"],
        ["🧠 Quick Quiz", "ℹ️ About Us"],
    ],
    resize_keyboard=True
)

# -----------------------------
# EDUCATIONAL LESSONS
# -----------------------------

LESSONS = [
    (
        "📘 LESSON 1: WHAT IS LEARNING?\n\n"
        "Learning is the process of gaining knowledge, "
        "skills and understanding through study and experience.\n\n"
        "Consistent learning helps improve knowledge over time."
    ),
    (
        "📘 LESSON 2: EFFECTIVE STUDY HABITS\n\n"
        "1. Set clear learning goals.\n"
        "2. Study in short focused sessions.\n"
        "3. Review what you learn.\n"
        "4. Practice regularly.\n\n"
        "Consistency is an important part of learning."
    ),
    (
        "📘 LESSON 3: CRITICAL THINKING\n\n"
        "Critical thinking means examining information "
        "carefully before accepting a conclusion.\n\n"
        "Ask questions, compare information and look "
        "for reliable evidence."
    ),
    (
        "📘 LESSON 4: BASIC FINANCIAL KNOWLEDGE\n\n"
        "Financial knowledge helps people understand "
        "how money is earned, saved and managed.\n\n"
        "Important concepts include budgeting, saving "
        "and responsible spending."
    ),
    (
        "📘 LESSON 5: TECHNOLOGY\n\n"
        "Technology involves tools and systems created "
        "to solve problems and make tasks easier.\n\n"
        "Learning basic digital skills can help you "
        "understand the modern world."
    ),
]

# -----------------------------
# EDUCATIONAL TOPICS
# -----------------------------

TOPICS = {
    "Technology": (
        "Technology explores tools, systems and innovations "
        "that help solve everyday problems."
    ),

    "Science": (
        "Science studies the natural world through "
        "observation, experiments and evidence."
    ),

    "Business": (
        "Business education covers entrepreneurship, "
        "management and basic financial concepts."
    ),

    "General Knowledge": (
        "General knowledge helps you understand people, "
        "places, history and the world around you."
    ),
}

# -----------------------------
# QUIZ DATA
# -----------------------------

QUIZZES = [
    {
        "question": "Which activity is an example of critical thinking?",
        "options": [
            "Accepting every claim",
            "Examining evidence before deciding",
            "Ignoring different opinions",
            "Guessing without checking",
        ],
        "answer": 1,
        "explanation": (
            "Critical thinking involves examining information "
            "and evidence before reaching a conclusion."
        ),
    },
    {
        "question": "What is a budget used for?",
        "options": [
            "Planning income and expenses",
            "Increasing unnecessary spending",
            "Avoiding financial planning",
            "Ignoring savings",
        ],
        "answer": 0,
        "explanation": (
            "A budget helps people plan how to use their money."
        ),
    },
    {
        "question": "What does science use to test ideas?",
        "options": [
            "Rumours",
            "Guesswork only",
            "Experiments and observations",
            "Opinions only",
        ],
        "answer": 2,
        "explanation": (
            "Science uses observations and experiments "
            "to investigate questions."
        ),
    },
]

# -----------------------------
# START COMMAND
# -----------------------------

async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    welcome = (
        "👋 Welcome to LearnPoint!\n\n"
        "Explore educational resources, discover new topics "
        "and improve your knowledge through simple lessons.\n\n"
        "Choose an option below to get started."
    )

    await update.message.reply_text(
        welcome,
        reply_markup=MENU
    )


# -----------------------------
# HELP COMMAND
# -----------------------------

async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    await update.message.reply_text(
        "📌 LEARNPOINT HELP\n\n"
        "/start - Open the main menu\n"
        "/help - View available commands\n\n"
        "Use the menu buttons to explore lessons, "
        "educational topics and quizzes.",
        reply_markup=MENU
    )


# -----------------------------
# DAILY LESSONS
# -----------------------------

async def daily_lessons(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    day = datetime.now(timezone.utc).timetuple().tm_yday

    lesson_index = (day - 1) % len(LESSONS)

    lesson = LESSONS[lesson_index]

    await update.message.reply_text(
        lesson,
        reply_markup=MENU
    )


# -----------------------------
# LEARN TOPICS
# -----------------------------

async def learn_topics(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    keyboard = [
        [
            InlineKeyboardButton(
                name,
                callback_data=f"topic:{name}"
            )
        ]
        for name in TOPICS
    ]

    await update.message.reply_text(
        "💡 Choose a topic to explore:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def topic_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query

    await query.answer()

    topic = query.data.split(":", 1)[1]

    description = TOPICS.get(topic)

    if not description:
        await query.edit_message_text(
            "Topic not found. Please try again."
        )
        return

    await query.edit_message_text(
        f"📚 {topic}\n\n{description}"
    )


# -----------------------------
# QUICK QUIZ
# -----------------------------

async def quick_quiz(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    keyboard = [
        [
            InlineKeyboardButton(
                option,
                callback_data=f"quiz:{i}"
            )
        ]
        for i, option in enumerate(QUIZZES[0]["options"])
    ]

    await update.message.reply_text(
        f"🧠 QUICK QUIZ\n\n{QUIZZES[0]['question']}",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def quiz_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query

    await query.answer()

    try:
        answer = int(query.data.split(":", 1)[1])
    except (ValueError, IndexError):
        await query.edit_message_text("Invalid answer. Please try again.")
        return

    quiz = QUIZZES[0]

    if answer == quiz["answer"]:
        result = "✅ Correct answer!"
    else:
        result = (
            f"❌ Incorrect answer.\n"
            f"Correct answer: {quiz['options'][quiz['answer']]}"
        )

    await query.edit_message_text(
        f"{result}\n\n"
        f"📖 Explanation:\n{quiz['explanation']}\n\n"
        "Keep learning with LearnPoint!"
    )


# -----------------------------
# ABOUT SECTION
# -----------------------------

async def about(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    await update.message.reply_text(
        "ℹ️ ABOUT LEARNPOINT\n\n"
        "LearnPoint provides simple educational lessons, "
        "general knowledge and interactive quizzes.\n\n"
        "Our goal is to make learning accessible and enjoyable.",
        reply_markup=MENU
    )


# -----------------------------
# MENU HANDLER
# -----------------------------

async def menu_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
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
            "Please select an option from the menu.",
            reply_markup=MENU
        )


# -----------------------------
# ERROR HANDLER
# -----------------------------

async def error_handler(
    update: object,
    context: ContextTypes.DEFAULT_TYPE
):
    logger.error(
        "An error occurred while processing an update.",
        exc_info=context.error
    )


# -----------------------------
# START BOT
# -----------------------------

def main():

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))

    app.add_handler(
        CallbackQueryHandler(
            topic_callback,
            pattern=r"^topic:"
        )
    )

    app.add_handler(
        CallbackQueryHandler(
            quiz_callback,
            pattern=r"^quiz:"
        )
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            menu_handler
        )
    )

    app.add_error_handler(error_handler)

    logger.info("LearnPointBot is starting...")

    app.run_polling(
        drop_pending_updates=True,
        allowed_updates=Update.ALL_TYPES
    )


if __name__ == "__main__":
    main()
    
