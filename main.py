import logging
import os
from decimal import Decimal
import requests
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger("plutcr_store")

BOT_TOKEN = os.getenv("BOT_TOKEN")
CRYPTO_TOKEN = os.getenv("CRYPTO_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is missing")
if not CRYPTO_TOKEN:
    raise RuntimeError("CRYPTO_TOKEN is missing")

PRICE_USD = os.getenv("PRICE_USD", "5")
CRYPTO_ASSET = os.getenv("CRYPTO_ASSET", "USDT")
CREATOR = os.getenv("CREATOR", "@techqy")
CREATOR_URL = os.getenv("CREATOR_URL", "https://t.me/techqy")
SUPPORT_URL = os.getenv("SUPPORT_URL", CREATOR_URL)
REVIEWS_URL = os.getenv("REVIEWS_URL", CREATOR_URL)

WELCOME = """Приветствуем вас в plutcr store!

Тут вы можете приобрести версию популярного игрового ПО Nevera для Standoff 2.

С Nevera вы сможете расширить возможности игрового процесса и сделать игру интереснее.

Наша команда разрабатывала этот софт для Standoff 2 в течение 3,8 месяцев.

В разработку вложено 17 983 ₽. Мы уделили большое внимание качеству, стабильности и исправлению обнаруженных дефектов.

Мы предлагаем наш софт по доступной цене. Продукт уже приобрели пользователи на общую сумму 7 890 ₽!

Дальше — больше.

С уважением, teach team!"""

def menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(f"🛒 Купить — ${PRICE_USD}", callback_data="buy")],
        [InlineKeyboardButton("💬 Поддержка", callback_data="support"),
         InlineKeyboardButton("✉️ Создателю", callback_data="creator")],
        [InlineKeyboardButton("⭐ Отзывы", callback_data="reviews")]
    ])

def back():
    return InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Назад", callback_data="back")]])

def crypto(method, payload=None):
    r = requests.post(
        f"https://pay.crypt.bot/api/{method}",
        headers={"Crypto-Pay-API-Token": CRYPTO_TOKEN},
        json=payload or {},
        timeout=20,
    )
    r.raise_for_status()
    data = r.json()
    if not data.get("ok"):
        raise RuntimeError(data.get("error", "Crypto Pay API error"))
    return data["result"]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message:
        await update.message.reply_text(WELCOME, reply_markup=menu())

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    if q.data == "back":
        await q.edit_message_text(WELCOME, reply_markup=menu())
        return

    if q.data == "buy":
        try:
            invoice = crypto("createInvoice", {
                "asset": CRYPTO_ASSET,
                "amount": str(Decimal(PRICE_USD)),
                "description": "plutcr store — digital product",
                "hidden_message": "Спасибо за оплату! Обратитесь в поддержку.",
            })
            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("💳 Оплатить через Crypto Bot", url=invoice["pay_url"])],
                [InlineKeyboardButton("⬅️ Назад", callback_data="back")]
            ])
            text = f"🛒 Заказ\n\nЦена: ${PRICE_USD} ({CRYPTO_ASSET})\nНажмите кнопку ниже для оплаты."
        except Exception:
            log.exception("Failed to create Crypto Pay invoice")
            kb = back()
            text = "❌ Не удалось создать счёт. Проверьте CRYPTO_TOKEN и настройки Crypto Pay."
        await q.edit_message_text(text, reply_markup=kb)
        return

    if q.data == "support":
        await q.edit_message_text("💬 Поддержка:", reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("Открыть поддержку", url=SUPPORT_URL)],
            [InlineKeyboardButton("⬅️ Назад", callback_data="back")]
        ]))
    elif q.data == "creator":
        await q.edit_message_text(f"👤 Создатель: {CREATOR}", reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("✉️ Написать", url=CREATOR_URL)],
            [InlineKeyboardButton("⬅️ Назад", callback_data="back")]
        ]))
    elif q.data == "reviews":
        await q.edit_message_text("⭐ Отзывы:", reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("Открыть отзывы", url=REVIEWS_URL)],
            [InlineKeyboardButton("⬅️ Назад", callback_data="back")]
        ]))

async def errors(update: object, context: ContextTypes.DEFAULT_TYPE):
    log.exception("Unhandled error", exc_info=context.error)

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_error_handler(errors)
    app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)

if __name__ == "__main__":
    main()
