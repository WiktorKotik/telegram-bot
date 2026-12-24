# -*- coding: utf-8 -*-
# Работа с базой данных PostgreSQL.
# Подключение через библиотеку psycopg (устанавливается из requirements.txt).
#
# Параметры подключения — как в ПР8 (FastAPI + ORM).
# Если у тебя другие порт/пароль — поменяй их в этих пяти строчках,
# они же используются в init_db.py.

from datetime import datetime

import psycopg

DB_HOST = "localhost"
DB_PORT = 5554       # стандартный порт у PostgreSQL — 5432
DB_NAME = "telegram_bot"
DB_USER = "postgres"
DB_PASSWORD = "postgres"


def connect():
    """Открывает соединение с базой. psycopg подключается по этим параметрам."""
    return psycopg.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
    )


def init_db():
    """Создаёт таблицу сообщений, если её ещё нет. Вызывается при каждом старте бота."""
    conn = connect()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id BIGSERIAL PRIMARY KEY,
            user_id BIGINT,
            username TEXT,
            text TEXT,
            persona TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()


def save_message(user_id: int, username: str, text: str, persona: str):
    """Сохраняет одно сообщение пользователя в базу."""
    conn = connect()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute(
        "INSERT INTO messages (user_id, username, text, persona, created_at) "
        "VALUES (%s, %s, %s, %s, %s)",
        (user_id, username, text, persona, now),
    )
    conn.commit()
    conn.close()


def count_messages(user_id: int) -> int:
    """Сколько всего сообщений от пользователя."""
    conn = connect()
    row = conn.execute(
        "SELECT COUNT(*) FROM messages WHERE user_id = %s", (user_id,)
    ).fetchone()
    conn.close()
    return row[0]


def last_messages(user_id: int, limit: int = 5) -> list:
    """Последние N сообщений пользователя (от новых к старым)."""
    conn = connect()
    rows = conn.execute(
        "SELECT text, persona, created_at FROM messages "
        "WHERE user_id = %s ORDER BY id DESC LIMIT %s",
        (user_id, limit),
    ).fetchall()
    conn.close()
    return rows
