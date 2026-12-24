# -*- coding: utf-8 -*-
# Телеграм-бот для общения.
# Автор: студент группы ПР25-106
# Библиотека: aiogram 3 (pip install aiogram)
#
# Как запустить:
# 1) Установить зависимости:  pip install -r requirements.txt
# 2) Вставить свой токен ниже (строка TELEGRAM_TOKEN).
# 3) Запустить:  python bot.py

import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart

import database
import replies

# --- НАСТРОЙКИ ---
# Токен бота берётся у @BotFather в Telegram.
# Как получить — по шагам написано в README.md.
TELEGRAM_TOKEN = "ВСТАВЬ_СВОЙ_ТОКЕН_СЮДА"

# Включаем понятные сообщения в консоли, чтобы видеть, что бот работает.
logging.basicConfig(level=logging.INFO)

# --- ПОДГОТОВКА ---
# Бот хранит настройку "текущая личность" для каждого пользователя.
# По умолчанию у всех стоит личность 1 (Дружелюбный).
user_personas = {}

bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher()


def get_persona_id(user_id: int) -> int:
    """Возвращает текущую личность пользователя (1 по умолчанию)."""
    return user_personas.get(user_id, 1)


# --- КОМАНДЫ ---

@dp.message(CommandStart())
async def cmd_start(message):
    user_id = message.from_user.id
    # При старте запоминаем, что у пользователя личность 1.
    if user_id not in user_personas:
        user_personas[user_id] = 1
    p = replies.get_personality(user_personas[user_id])
    await message.answer(
        f"Привет! Я бот для общения.\n\n"
        f"Сейчас мой характер: {p['name']} — {p['about']}.\n\n"
        f"Просто напиши мне что-нибудь, я отвечу.\n"
        f"Команды можно посмотреть через /help"
    )


@dp.message(Command("help"))
async def cmd_help(message):
    await message.answer(
        "Мои команды:\n"
        "/start — начать заново\n"
        "/help — этот список\n"
        "/personas — список моих характеров\n"
        "/persona — сменить характер на следующий\n"
        "/stats — сколько сообщений ты мне написал\n"
        "/history — твои последние 5 сообщений\n\n"
        "А ещё я просто болтаю — пиши что угодно без команд 🙂"
    )


@dp.message(Command("personas"))
async def cmd_personas(message):
    await message.answer(
        "Мои характеры:\n\n" + replies.list_personalities() +
        "\n\nСменить: команда /persona или /persona <номер>."
    )


@dp.message(Command("persona"))
async def cmd_persona(message):
    user_id = message.from_user.id
    args = (message.text or "").split(maxsplit=1)
    all_ids = [p["id"] for p in replies.PERSONALITIES]

    if len(args) == 2 and args[1].strip().isdigit():
        # Пользователь выбрал номер сам: /persona 2
        number = int(args[1].strip())
        if number in all_ids:
            user_personas[user_id] = number
            p = replies.get_personality(number)
            await message.answer(f"Включил характер: {p['name']} — {p['about']}")
        else:
            await message.answer(f"Нет такого характера. Есть номера: {all_ids}")
    else:
        # Без номера — переключаем на следующий по кругу.
        current = get_persona_id(user_id)
        next_id = all_ids[(all_ids.index(current) + 1) % len(all_ids)]
        user_personas[user_id] = next_id
        p = replies.get_personality(next_id)
        await message.answer(f"Меняю характер. Теперь я: {p['name']} — {p['about']}")


@dp.message(Command("stats"))
async def cmd_stats(message):
    total = database.count_messages(message.from_user.id)
    await message.answer(f"Ты написал мне {total} сообщений(я). База ведёт учёт 😄")


@dp.message(Command("history"))
async def cmd_history(message):
    rows = database.last_messages(message.from_user.id, 5)
    if not rows:
        await message.answer("История пуста — напиши мне что-нибудь!")
        return
    lines = []
    for text, persona, created in rows:
        # Обрезаем слишком длинные сообщения, чтобы не засорять чат.
        short = text if len(text) <= 60 else text[:60] + "…"
        lines.append(f"[{created}] ({persona}) {short}")
    await message.answer("Твои последние сообщения:\n" + "\n".join(lines))


# --- ОБЫЧНЫЕ СООБЩЕНИЯ ---

@dp.message(F.text)
async def chat(message):
    user_id = message.from_user.id
    username = message.from_user.username or message.from_user.full_name
    text = message.text or ""

    persona_id = get_persona_id(user_id)
    persona_name = replies.get_personality(persona_id)["name"]

    # Сохраняем сообщение в базу.
    database.save_message(user_id, username, text, persona_name)

    # Генерируем ответ в стиле текущей личности.
    await message.answer(replies.generate_reply(persona_id, text))


# --- ЗАПУСК ---

if __name__ == "__main__":
    try:
        database.init_db()
    except Exception as e:
        # Если база не подключается — объясняем пользователю, что делать.
        print("ОШИБКА: не удалось подключиться к базе данных PostgreSQL.")
        print("Проверь: 1) сервер PostgreSQL запущен; 2) данные подключения в database.py верные.")
        print("Если базу telegram_bot ещё не создавал — сначала выполни: python init_db.py")
        print("Текст ошибки:", e)
        exit(1)
    print("Бот запущен! Чтобы остановить — нажми Ctrl+C в терминале.")
    dp.run_polling(bot)
