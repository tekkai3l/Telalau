# Teach Team Bot — Railway

1. Создайте Railway Service и загрузите эту папку.
2. Railway найдёт Dockerfile в корне.
3. В Variables добавьте BOT_TOKEN и значения из .env.example.
4. Deploy.
5. Если требуется Start Command: python main.py.

Бот использует Telegram polling, публичный webhook-порт не нужен.

Важно: токены, опубликованные в чате, считаются скомпрометированными. Перевыпустите Telegram-токен и добавьте новый в Railway Variables.
