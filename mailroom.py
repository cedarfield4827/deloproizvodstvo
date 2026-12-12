"""Локальный журнал входящих писем."""

import argparse
import sqlite3
from datetime import date
from pathlib import Path


def register(db, sender, ref, subject, executor, due):
    values = [s.strip() for s in (sender, ref, subject, executor)]
    if not all(values):
        raise ValueError("Заполните все поля письма")
    deadline = date.fromisoformat(due).isoformat()
    cursor = db.execute(
        "INSERT INTO mail(sender, ref, subject, executor, due) "
        "VALUES (?, ?, ?, ?, ?)",
        (*values, deadline),
    )
    return cursor.lastrowid


def close(db, number, reply):
    if not reply.strip():
        raise ValueError("Укажите номер ответа")
    result = db.execute(
        "UPDATE mail SET reply = ? WHERE id = ? AND reply IS NULL",
        (reply.strip(), number),
    )
    if not result.rowcount:
        raise ValueError("Нет открытого письма с таким номером")


def letters(db, day=None):
    query = "SELECT * FROM mail"
    params = ()
    if day:
        # Письмо со сроком сегодня ещё можно исполнить вовремя.
        query += " WHERE due < ? AND reply IS NULL"
        params = (date.fromisoformat(day).isoformat(),)
    return db.execute(query + " ORDER BY due, id", params).fetchall()


def connect(path):
    db = sqlite3.connect(path)
    schema = Path(__file__).with_name("schema.sql")
    db.executescript(schema.read_text(encoding="utf-8"))
    return db


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default="mail.db")
    commands = parser.add_subparsers(dest="action", required=True)
    add = commands.add_parser("add", help="Регистрация письма")
    for field in ("sender", "ref", "subject", "executor", "due"):
        add.add_argument(field)
    commands.add_parser("list", help="Весь журнал")
    overdue = commands.add_parser("late", help="Просроченные письма")
    overdue.add_argument("day", nargs="?", default=date.today().isoformat())
    done = commands.add_parser("close", help="Запись ответа")
    done.add_argument("number", type=int)
    done.add_argument("reply")
    args = parser.parse_args()
    db = connect(args.db)
    try:
        with db:
            if args.action == "add":
                key = register(db, args.sender, args.ref, args.subject,
                               args.executor, args.due)
                print(f"Входящий номер: {key}")
            elif args.action == "close":
                close(db, args.number, args.reply)
                print(f"Письмо {args.number} закрыто. Ответ {args.reply}")
            else:
                rows = letters(db, getattr(args, "day", None))
                for key, sender, ref, subject, person, due, reply in rows:
                    state = reply or "открыто"
                    print(f"{key} | {sender} {ref} | {subject} | "
                          f"{person} | {due} | {state}")
                print(f"Всего: {len(rows)}")
    except sqlite3.IntegrityError:
        parser.exit(1, "Письмо с таким номером от отправителя уже есть\n")
    except ValueError as error:
        parser.exit(1, f"{error}\n")
    finally:
        db.close()


if __name__ == "__main__":
    main()
