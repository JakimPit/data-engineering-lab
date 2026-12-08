"""Запуск одного SQL-запроса над учебной партией событий в SQLite."""
import argparse
import csv
from pathlib import Path
import sqlite3
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="Путь к SQL-файлу")
    parser.add_argument("--events", nargs="*", help="Идентификаторы событий; без значений — пустая партия")
    args = parser.parse_args()
    db = sqlite3.connect(":memory:")
    try:
        events = args.events
        if events is None:
            fixture = Path(__file__).parent / "examples/event-counts/events.csv"
            with fixture.open(encoding="utf-8-sig", newline="") as stream:
                events = [row["event_id"] for row in csv.DictReader(stream)]
        db.execute("CREATE TABLE events (event_id TEXT NOT NULL)")
        db.executemany("INSERT INTO events VALUES (?)", ((item,) for item in events))
        db.execute("PRAGMA query_only=ON")
        query = db.execute(args.file.read_text(encoding="utf-8-sig"))
        if not query.description:
            parser.error("В файле должен быть запрос SELECT, возвращающий строки")
        print("\t".join(column[0] for column in query.description))
        total = 0
        for row in query:
            print("\t".join(str(value) for value in row))
            total += 1
        print(f"Строк: {total}")
    except (OSError, sqlite3.Error) as error:
        sys.exit(str(error))
    finally:
        db.close()


if __name__ == "__main__":
    main()
