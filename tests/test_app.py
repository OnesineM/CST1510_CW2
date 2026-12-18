import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from country_data import (
    add_country,
    create_countries_table,
    delete_country,
    get_country,
    load_countries_from_csv,
    update_cases,
)
from database import create_tables, login_user_db, register_user_db
from load_data import hash_password, is_valid_hash


@pytest.fixture
def conn():
    connection = sqlite3.connect(":memory:")
    create_tables(connection)
    create_countries_table(connection)
    yield connection
    connection.close()


# ---- Hashing ----

def test_hash_is_not_plain_text():
    assert hash_password("Password123") != "Password123"


def test_same_password_gives_different_hashes():
    assert hash_password("Password123") != hash_password("Password123")


def test_correct_password_matches_hash():
    hashed = hash_password("Password123")
    assert is_valid_hash("Password123", hashed) is True


def test_wrong_password_does_not_match_hash():
    hashed = hash_password("Password123")
    assert is_valid_hash("wrongpass", hashed) is False


# ---- Register and login ----

def test_register_new_user(conn):
    assert register_user_db(conn, "alice", "Password123") is True


def test_duplicate_username_rejected(conn):
    register_user_db(conn, "alice", "Password123")
    assert register_user_db(conn, "alice", "OtherPass456") is False


def test_empty_username_rejected(conn):
    assert register_user_db(conn, "", "Password123") is False


def test_login_success(conn):
    register_user_db(conn, "alice", "Password123")
    assert login_user_db(conn, "alice", "Password123") is True


def test_login_wrong_password(conn):
    register_user_db(conn, "alice", "Password123")
    assert login_user_db(conn, "alice", "wrongpass") is False


def test_login_unknown_user(conn):
    assert login_user_db(conn, "nobody", "Password123") is False


def test_password_is_stored_as_hash(conn):
    register_user_db(conn, "alice", "Password123")
    stored = conn.execute(
        "SELECT password_hash FROM users WHERE username = ?", ("alice",)
    ).fetchone()[0]
    assert stored != "Password123"


# ---- Countries: create, read, update, delete ----

def test_add_and_get_country(conn):
    assert add_country(conn, "Testland", "Europe", 100) is True
    assert get_country(conn, "Testland") == ("Testland", "Europe", 100, None, None)


def test_get_missing_country_returns_none(conn):
    assert get_country(conn, "Atlantis") is None


def test_update_changes_only_the_target(conn):
    add_country(conn, "A", "Europe", 1)
    add_country(conn, "B", "Europe", 2)
    assert update_cases(conn, "A", 999) is True
    assert get_country(conn, "A")[2] == 999
    assert get_country(conn, "B")[2] == 2


def test_update_missing_country_returns_false(conn):
    assert update_cases(conn, "Atlantis", 5) is False


def test_delete_removes_only_the_target(conn):
    add_country(conn, "A", "Europe", 1)
    add_country(conn, "B", "Europe", 2)
    assert delete_country(conn, "A") is True
    assert get_country(conn, "A") is None
    assert get_country(conn, "B") is not None


def test_sql_injection_text_is_treated_as_plain_text(conn):
    add_country(conn, "A", "Europe", 1)
    assert get_country(conn, "x' OR '1'='1") is None
    assert get_country(conn, "A") is not None


def test_load_csv_handles_missing_population(conn, tmp_path):
    csv_file = tmp_path / "raw.csv"
    csv_file.write_text(
        "country,continent,cases,deaths,population\n"
        "Testland,Europe,100,5,\n"
    )
    assert load_countries_from_csv(conn, csv_file) == 1
    assert get_country(conn, "Testland") == ("Testland", "Europe", 100, 5, None)