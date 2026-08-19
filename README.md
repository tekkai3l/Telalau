# plutcr store — Railway

Telegram shop template for a legal digital product.

## Railway Variables
BOT_TOKEN=...
CRYPTO_TOKEN=...
CRYPTO_ASSET=USDT
CREATOR=@techqy
CREATOR_URL=https://t.me/techqy
SUPPORT_URL=https://t.me/techqy
DB_PATH=bot.db

## Plans
1 день — 60₽
7 дней — 400₽
15 дней — 600₽
30 дней — 1300₽
Навсегда — 5600₽

## Admins
6033019538
8488518682

## Commands
/send сообщение — рассылка всем пользователям, которые запускали бота.
/send @username сообщение — отправка одному известному пользователю.

Администраторское сообщение:
📨: "текст"
От администратора ADMIN_ID

## Notes
Отзывы ведут на указанный Telegram-канал.
Crypto Pay создаёт счёт через официальный API.
Для сохранения SQLite между Railway redeploy желательно подключить persistent volume
и указать DB_PATH на путь внутри volume.

Не помещайте секретные токены в исходники. Если токены ранее публиковались,
отзовите/перевыпустите их и используйте новые значения в Railway Variables.
