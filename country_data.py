import sqlite3
from pathlib import Path

import pandas as pd

from database import get_connection

CSV_PATH = Path(__file__).parent / "DATA" / "raw.csv"


def create_countries_table(conn):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS countries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            country TEXT NOT NULL UNIQUE,
            continent TEXT NOT NULL,
            cases INTEGER NOT NULL,
            deaths INTEGER,
            population INTEGER
        )
        """
    )
    conn.commit()


def to_int_or_none(value):
    if pd.isna(value):
        return None
    return int(value)


def load_countries_from_csv(conn, csv_path=CSV_PATH):
    df = pd.read_csv(csv_path)
    added = 0
    for row in df.itertuples(index=False):
        cursor = conn.execute(
            "INSERT OR IGNORE INTO countries "
            "(country, continent, cases, deaths, population) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                row.country,
                row.continent,
                int(row.cases),
                to_int_or_none(row.deaths),
                to_int_or_none(row.population),
            ),
        )
        added += cursor.rowcount
    conn.commit()
    return added


def add_country(conn, country, continent, cases, deaths=None, population=None):
    try:
        conn.execute(
            "INSERT INTO countries (country, continent, cases, deaths, population) "
            "VALUES (?, ?, ?, ?, ?)",
            (country, continent, cases, deaths, population),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def get_country(conn, country):
    return conn.execute(
        "SELECT country, continent, cases, deaths, population "
        "FROM countries WHERE country = ?",
        (country,),
    ).fetchone()


def get_all_countries(conn, continent=None):
    if continent:
        return conn.execute(
            "SELECT country, continent, cases, deaths, population "
            "FROM countries WHERE continent = ? ORDER BY cases DESC",
            (continent,),
        ).fetchall()
    return conn.execute(
        "SELECT country, continent, cases, deaths, population "
        "FROM countries ORDER BY cases DESC"
    ).fetchall()


def update_cases(conn, country, new_cases):
    cursor = conn.execute(
        "UPDATE countries SET cases = ? WHERE country = ?",
        (new_cases, country),
    )
    conn.commit()
    return cursor.rowcount > 0


def delete_country(conn, country):
    cursor = conn.execute(
        "DELETE FROM countries WHERE country = ?",
        (country,),
    )
    conn.commit()
    return cursor.rowcount > 0


if __name__ == "__main__":
    conn = get_connection()
    create_countries_table(conn)
    print("Loaded:", load_countries_from_csv(conn))
    print("Read:", get_country(conn, "UK"))
    print("Update:", update_cases(conn, "UK", 123))
    print("After update:", get_country(conn, "UK"))
    print("Delete:", delete_country(conn, "UK"))
    print("After delete:", get_country(conn, "UK"))
    conn.close()