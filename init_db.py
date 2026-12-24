# -*- coding: utf-8 -*-
# Первичная настройка базы данных. Запускается ОДИН РАЗ перед первым
# запуском бота: python init_db.py
#
# Скрипт: 1) создаёт базу telegram_bot (если её ещё нет),
#         2) создаёт в ней таблицу messages.

import psycopg

from database import DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD


def main():
    # Шаг 1. Подключаемся к служебной базе postgres (она всегда есть),
    # чтобы иметь право создавать новые базы.
    print("Проверяю подключение к PostgreSQL...")
    try:
        conn = psycopg.connect(
            dbname="postgres",
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT,
        )
    except psycopg.OperationalError as e:
        print("Не удалось подключиться к серверу PostgreSQL.")
        print("Проверь, что: сервер запущен, пароль в database.py верный.")
        print("Текст ошибки:", e)
        return

    # Шаг 2. Создаём базу telegram_bot. CREATE DATABASE нельзя выполнять
    # внутри транзакции, поэтому включаем autocommit.
    conn.autocommit = True
    try:
        conn.execute(f"CREATE DATABASE {DB_NAME}")
        print(f"База {DB_NAME} создана.")
    except psycopg.errors.DuplicateDatabase:
        print(f"База {DB_NAME} уже существует — это нормально.")
    conn.close()

    # Шаг 3. Подключаемся к нашей базе и создаём таблицу.
    from database import init_db
    init_db()
    print("Таблица messages готова.")
    print("Готово! Теперь можно запускать бота: python bot.py")


if __name__ == "__main__":
    main()
