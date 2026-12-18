import sqlite3
from pathlib import Path

from load_data import hash_password, is_valid_hash

DB_PATH = Path(__file__).parent / "DATA" / "app.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def create_tables(conn):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        )
        """
    )
    conn.commit()


def register_user_db(conn, username, password):
    if not username or not password:
        return False
    try:
        conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, hash_password(password)),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def login_user_db(conn, username, password):
    row = conn.execute(
        "SELECT password_hash FROM users WHERE username = ?",
        (username,),
    ).fetchone()
    if row is None:
        return False
    return is_valid_hash(password, row[0])


if __name__ == "__main__":
    conn = get_connection()
    create_tables(conn)
    print(register_user_db(conn, "dbuser", "Password123"))
    print(login_user_db(conn, "dbuser", "Password123"))
    print(login_user_db(conn, "dbuser", "wrongpass"))
    print(login_user_db(conn, "nobody", "Password123"))
    conn.close()
