import logging
import os
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("teach_team_bot")

BOT_TOKEN = os.getenv("BOT_TOKEN")
CREATOR = os.getenv("CREATOR", "@techqy")
TEAM_NAME = os.getenv("TEAM_NAME", "Teach Team")
PRODUCT_NAME = os.getenv("PRODUCT_NAME", "ПО Teach Team")
PRICE_RUB = os.getenv("PRICE_RUB", "400")
PRICE_USD = os.getenv("PRICE_USD", "5")
REVIEWS_URL = os.getenv("REVIEWS_URL", "")
SUPPORT_URL = os.getenv("SUPPORT_URL", "")
CREATOR_URL = os.getenv("CREATOR_URL", "https://t.me/techqy")
PAYMENT_URL = os.getenv("PAYMENT_URL", "")

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is not set. Add it to Railway Variables.")

def menu():
    rows = [
        [InlineKeyboardButton(f"🛒 Купить — {PRICE_USD}$ / {PRICE_RUB}₽", callback_data="buy")],
        [
            InlineKeyboardButton("💬 Поддержка", callback_data="support"),
            InlineKeyboardButton("✉️ Создателю", callback_data="creator"),
        ],
        [InlineKeyboardButton("⭐ Отзывы", callback_data="reviews")],
    ]
    return InlineKeyboardMarkup(rows)

WELCOME = f"""👋 Привет! Добро пожаловать в {TEAM_NAME}.

Здесь можно приобрести {PRODUCT_NAME} — легальный цифровой продукт от нашей команды.

💰 Цена: {PRICE_USD}$ / {PRICE_RUB}₽

На разработку и улучшение проекта уже было вложено 16 450 ₽.
Небольшая стоимость продукта помогает нам продолжать разработку, исправлять ошибки и выпускать обновления.

Создатель: {CREATOR}

Выберите действие ниже 👇"""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(WELCOME, reply_markup=menu())

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "buy":
        if PAYMENT_URL:
            text = (
                f"🛒 {PRODUCT_NAME}\n\n"
                f"Стоимость: {PRICE_USD}$ / {PRICE_RUB}₽\n\n"
                "Для оплаты нажмите кнопку ниже. После оплаты свяжитесь с поддержкой "
                "для получения легального цифрового продукта."
            )
            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("💳 Перейти к оплате", url=PAYMENT_URL)],
                [InlineKeyboardButton("⬅️ Назад", callback_data="back")],
            ])
        else:
            text = (
                f"🛒 {PRODUCT_NAME}\n\n"
                f"Стоимость: {PRICE_USD}$ / {PRICE_RUB}₽\n\n"
                "Платёжная ссылка пока не настроена. Обратитесь в поддержку."
            )
            kb = InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Назад", callback_data="back")]])
        await query.edit_message_text(text, reply_markup=kb)

    elif query.data == "support":
        if SUPPORT_URL:
            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("💬 Открыть поддержку", url=SUPPORT_URL)],
                [InlineKeyboardButton("⬅️ Назад", callback_data="back")],
            ])
            text = "💬 Нужна помощь? Нажмите кнопку ниже."
        else:
            kb = InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Назад", callback_data="back")]])
            text = f"💬 Поддержка: напишите создателю {CREATOR}."
        await query.edit_message_text(text, reply_markup=kb)

    elif query.data == "creator":
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("✉️ Написать создателю", url=CREATOR_URL)],
            [InlineKeyboardButton("⬅️ Назад", callback_data="back")],
        ])
        await query.edit_message_text(
            f"✉️ Создатель: {CREATOR}\n\nПо вопросам проекта и сотрудничества используйте кнопку ниже.",
            reply_markup=kb,
        )

    elif query.data == "reviews":
        if REVIEWS_URL:
            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("⭐ Открыть отзывы", url=REVIEWS_URL)],
                [InlineKeyboardButton("⬅️ Назад", callback_data="back")],
            ])
            text = "⭐ Отзывы пользователей:"
        else:
            kb = InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Назад", callback_data="back")]])
            text = "⭐ Раздел отзывов пока не настроен."
        await query.edit_message_text(text, reply_markup=kb)

    elif query.data == "back":
        await query.edit_message_text(WELCOME, reply_markup=menu())

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.exception("Unhandled exception", exc_info=context.error)

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.add_error_handler(error_handler)
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
