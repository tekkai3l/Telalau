# Teach Team Telegram Bot

Готовый Telegram-бот-магазин для легального цифрового продукта.

## 1. Безопасность

Токены, которые были опубликованы в чате, нельзя использовать в проекте.
Перевыпустите токен бота и добавьте новый токен только в Railway Variables.

## 2. Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export BOT_TOKEN="ВАШ_НОВЫЙ_ТОКЕН"
python main.py
```

Windows PowerShell:

```powershell
$env:BOT_TOKEN="ВАШ_НОВЫЙ_ТОКЕН"
python main.py
```

## 3. Railway

1. Создайте новый проект в Railway.
2. Выберите Deploy from GitHub или загрузите этот проект через CLI.
3. Railway увидит Dockerfile и соберёт контейнер.
4. В Variables добавьте:
   - `BOT_TOKEN` — новый токен Telegram-бота
   - `CREATOR=@techqy`
   - `TEAM_NAME=Teach Team`
   - `PRODUCT_NAME=ПО Teach Team`
   - `PRICE_RUB=400`
   - `PRICE_USD=5`
   - `PAYMENT_URL` — ссылка на легальную оплату
   - `SUPPORT_URL` — ссылка на поддержку (опционально)
   - `REVIEWS_URL` — ссылка на отзывы (опционально)
   - `CREATOR_URL=https://t.me/techqy`
5. Нажмите Deploy.

Стартовая команда уже задаётся Dockerfile: `python main.py`.

## 4. Кнопки

- Купить
- Поддержка
- Создателю
- Отзывы

Бот работает через polling, поэтому отдельный публичный домен Railway для Telegram webhook не требуется.

## 5. Оплата

В этой безопасной версии `PAYMENT_URL` — обычная ссылка на платёжную страницу.
Для полноценной автоматической проверки криптоплатежей подключите официальный API выбранного платёжного провайдера и храните его API-ключ в Railway Variables.
