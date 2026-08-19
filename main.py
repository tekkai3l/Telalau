import logging
import os
import sqlite3
from html import escape

import requests
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger("store_bot")

BOT_TOKEN = os.getenv("BOT_TOKEN")
CRYPTO_TOKEN = os.getenv("CRYPTO_TOKEN")
if not BOT_TOKEN or not CRYPTO_TOKEN:
    raise RuntimeError("Set BOT_TOKEN and CRYPTO_TOKEN in Railway Variables.")

ADMIN_IDS = {6033019538, 8488518682}
CREATOR = os.getenv("CREATOR", "@techqy")
CREATOR_URL = os.getenv("CREATOR_URL", "https://t.me/techqy")
SUPPORT_URL = os.getenv("SUPPORT_URL", CREATOR_URL)
REVIEWS_URL = "https://t.me/+KvvwPXzbfzI4NmQ1"
CRYPTO_ASSET = os.getenv("CRYPTO_ASSET", "USDT")
DB_PATH = os.getenv("DB_PATH", "bot.db")

PLANS = {
    "1d": ("1 день", "60"),
    "7d": ("7 дней", "400"),
    "15d": ("15 дней", "600"),
    "30d": ("30 дней", "1300"),
    "forever": ("Навсегда", "5600"),
}

WELCOME = """<b>Приветствуем вас в plutcr store!</b>

<b>Тут вы можете приобрести версию популярного игрового ПО для Standoff 2.</b>

<b>С нашим продуктом вы сможете расширить возможности игрового процесса и сделать игру интереснее.</b>

<b>Наша команда разрабатывала этот софт для Standoff 2 в течение 3,8 месяцев.</b>

<b>В разработку вложено 17 983 ₽. Мы уделили большое внимание качеству, стабильности и исправлению обнаруженных дефектов.</b>

<b>Мы предлагаем наш софт по доступной цене. Продукт уже приобрели пользователи на общую сумму 7 890 ₽!</b>

<b>Дальше — больше.</b>

<b>С уважением, teach team!</b>"""


def db():
    con = sqlite3.connect(DB_PATH)
    con.execute(
        "CREATE TABLE IF NOT EXISTS users "
        "(user_id INTEGER PRIMARY KEY, username TEXT)"
    )
    con.commit()
    return con


def remember(user):
    if not user:
        return
    con = db()
    con.execute(
        "INSERT OR REPLACE INTO users(user_id, username) VALUES (?, ?)",
        (user.id, (user.username or "").lower()),
    )
    con.commit()
    con.close()


def is_admin(user_id):
    return user_id in ADMIN_IDS


def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🛒 Купить", callback_data="plans")],
        [
            InlineKeyboardButton("💬 Поддержка", callback_data="support"),
            InlineKeyboardButton("✉️ Создателю", callback_data="creator"),
        ],
        [InlineKeyboardButton("⭐ Отзывы", url=REVIEWS_URL)],
    ])


def plans_menu():
    rows = [
        [InlineKeyboardButton(f"{name} — {price}₽", callback_data=f"plan:{key}")]
        for key, (name, price) in PLANS.items()
    ]
    rows.append([InlineKeyboardButton("⬅️ Назад", callback_data="back")])
    return InlineKeyboardMarkup(rows)


def crypto_api(method, payload):
    response = requests.post(
        f"https://pay.crypt.bot/api/{method}",
        headers={"Crypto-Pay-API-Token": CRYPTO_TOKEN},
        json=payload,
        timeout=20,
    )
    response.raise_for_status()
    data = response.json()
    if not data.get("ok"):
        raise RuntimeError(data.get("error", "Crypto Pay API error"))
    return data["result"]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    remember(update.effective_user)
    await update.message.reply_text(
        WELCOME, parse_mode=ParseMode.HTML, reply_markup=main_menu()
    )


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    remember(query.from_user)

    if query.data == "back":
        await query.edit_message_text(
            WELCOME, parse_mode=ParseMode.HTML, reply_markup=main_menu()
        )
        return

    if query.data == "plans":
        await query.edit_message_text(
            "<b>Выберите срок:</b>",
            parse_mode=ParseMode.HTML,
            reply_markup=plans_menu(),
        )
        return

    if query.data.startswith("plan:"):
        key = query.data.split(":", 1)[1]
        if key not in PLANS:
            return

        name, price = PLANS[key]
        try:
            invoice = crypto_api("createInvoice", {
                "asset": CRYPTO_ASSET,
                "amount": price,
                "description": f"Digital product — {name}",
            })
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("💳 Оплатить через Crypto Bot", url=invoice["pay_url"])],
                [InlineKeyboardButton("⬅️ Назад", callback_data="plans")],
            ])
            text = (
                f"<b>🛒 {name}</b>\n\n"
                f"<b>Цена: {price}₽</b>\n\n"
                "<b>Нажмите кнопку ниже для оплаты.</b>"
            )
        except Exception:
            log.exception("Crypto invoice creation failed")
            keyboard = plans_menu()
            text = "<b>❌ Не удалось создать счёт. Проверьте настройки Crypto Pay.</b>"

        await query.edit_message_text(
            text, parse_mode=ParseMode.HTML, reply_markup=keyboard
        )
        return

    if query.data == "support":
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("💬 Открыть поддержку", url=SUPPORT_URL)],
            [InlineKeyboardButton("⬅️ Назад", callback_data="back")],
        ])
        await query.edit_message_text(
            "<b>💬 Поддержка</b>",
            parse_mode=ParseMode.HTML,
            reply_markup=keyboard,
        )
        return

    if query.data == "creator":
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("✉️ Написать создателю", url=CREATOR_URL)],
            [InlineKeyboardButton("⬅️ Назад", callback_data="back")],
        ])
        await query.edit_message_text(
            f"<b>👤 Создатель: {escape(CREATOR)}</b>",
            parse_mode=ParseMode.HTML,
            reply_markup=keyboard,
        )


async def send_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin-only:
    /send message
    /send @username message
    """
    if not is_admin(update.effective_user.id):
        return

    parts = update.message.text.split(maxsplit=2)

    if len(parts) < 2:
        await update.message.reply_text(
            "<b>Использование:\n/send сообщение\n/send @username сообщение</b>",
            parse_mode=ParseMode.HTML,
        )
        return

    target_username = None
    if parts[1].startswith("@"):
        if len(parts) < 3:
            await update.message.reply_text(
                "<b>Укажите сообщение после @username.</b>",
                parse_mode=ParseMode.HTML,
            )
            return
        target_username = parts[1][1:].lower()
        message_text = parts[2]
    else:
        message_text = update.message.text.partition(" ")[2]

    payload = (
        f'<b>📨: "{escape(message_text)}"</b>\n'
        f'<b>От администратора {update.effective_user.id}</b>'
    )

    con = db()
    if target_username:
        row = con.execute(
            "SELECT user_id FROM users WHERE username = ?",
            (target_username,),
        ).fetchone()
        con.close()

        if not row:
            await update.message.reply_text(
                "<b>Пользователь не найден. Он должен сначала открыть бота и нажать /start.</b>",
                parse_mode=ParseMode.HTML,
            )
            return
        user_ids = [row[0]]
    else:
        user_ids = [row[0] for row in con.execute("SELECT user_id FROM users")]
        con.close()

    sent = 0
    for user_id in user_ids:
        try:
            await context.bot.send_message(
                user_id, payload, parse_mode=ParseMode.HTML
            )
            sent += 1
        except Exception:
            log.warning("Failed to send message to %s", user_id)

    await update.message.reply_text(
        f"<b>Готово. Отправлено: {sent} из {len(user_ids)}.</b>",
        parse_mode=ParseMode.HTML,
    )


async def error_handler(update, context):
    log.exception("Unhandled bot error", exc_info=context.error)


def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("send", send_command))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_error_handler(error_handler)
    log.info("Bot started")
    app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)


if __name__ == "__main__":
    main()
