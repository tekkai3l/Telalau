import logging
import os
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN environment variable is required.")

CREATOR = os.environ.get("CREATOR", "@techqy")
TEAM_NAME = os.environ.get("TEAM_NAME", "Teach Team")
PRODUCT_NAME = os.environ.get("PRODUCT_NAME", "ПО Teach Team")
PRICE_RUB = os.environ.get("PRICE_RUB", "400")
PRICE_USD = os.environ.get("PRICE_USD", "5")
PAYMENT_URL = os.environ.get("PAYMENT_URL", "")
SUPPORT_URL = os.environ.get("SUPPORT_URL", "")
REVIEWS_URL = os.environ.get("REVIEWS_URL", "")
CREATOR_URL = os.environ.get("CREATOR_URL", "https://t.me/techqy")

WELCOME = f"""👋 Привет! Добро пожаловать в {TEAM_NAME}.

🛍 Здесь можно приобрести {PRODUCT_NAME} — легальный цифровой продукт нашей команды.

💰 Цена: {PRICE_USD}$ / {PRICE_RUB}₽

На разработку и улучшение проекта уже вложено 16 450 ₽.
Небольшая цена помогает нам продолжать разработку, исправлять ошибки и выпускать обновления.

👤 Создатель: {CREATOR}

Выберите действие:"""

def main_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(f"🛒 Купить — {PRICE_USD}$ / {PRICE_RUB}₽", callback_data="buy")],
        [InlineKeyboardButton("💬 Поддержка", callback_data="support"),
         InlineKeyboardButton("✉️ Создателю", callback_data="creator")],
        [InlineKeyboardButton("⭐ Отзывы", callback_data="reviews")],
    ])

def back_keyboard():
    return InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Назад", callback_data="back")]])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message:
        await update.message.reply_text(WELCOME, reply_markup=main_keyboard())

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if not query:
        return
    await query.answer()

    if query.data == "back":
        await query.edit_message_text(WELCOME, reply_markup=main_keyboard())
        return

    if query.data == "buy":
        if PAYMENT_URL:
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("💳 Перейти к оплате", url=PAYMENT_URL)],
                [InlineKeyboardButton("⬅️ Назад", callback_data="back")]
            ])
            text = f"🛒 {PRODUCT_NAME}\n\nСтоимость: {PRICE_USD}$ / {PRICE_RUB}₽\n\nНажмите кнопку ниже для оплаты."
        else:
            keyboard = back_keyboard()
            text = f"🛒 {PRODUCT_NAME}\n\nСтоимость: {PRICE_USD}$ / {PRICE_RUB}₽\n\nПлатёжная ссылка пока не настроена.\nОбратитесь к создателю: {CREATOR}"
    elif query.data == "support":
        if SUPPORT_URL:
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("💬 Открыть поддержку", url=SUPPORT_URL)],
                [InlineKeyboardButton("⬅️ Назад", callback_data="back")]
            ])
            text = "💬 Нажмите кнопку ниже, чтобы открыть поддержку."
        else:
            keyboard = back_keyboard()
            text = f"💬 Поддержка: {CREATOR}"
    elif query.data == "creator":
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("✉️ Написать создателю", url=CREATOR_URL)],
            [InlineKeyboardButton("⬅️ Назад", callback_data="back")]
        ])
        text = f"👤 Создатель: {CREATOR}"
    elif query.data == "reviews":
        if REVIEWS_URL:
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("⭐ Открыть отзывы", url=REVIEWS_URL)],
                [InlineKeyboardButton("⬅️ Назад", callback_data="back")]
            ])
            text = "⭐ Отзывы пользователей:"
        else:
            keyboard = back_keyboard()
            text = "⭐ Раздел отзывов пока не настроен."
    else:
        return

    await query.edit_message_text(text, reply_markup=keyboard)

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.exception("Telegram bot error", exc_info=context.error)

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_error_handler(error_handler)
    logger.info("Teach Team bot is starting...")
    app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)

if __name__ == "__main__":
    main()
