import bcrypt
from pathlib import Path
import sqlite3

USERS_FILE = Path(__file__).parent / "DATA" / "users.txt"
DB_PATH = Path(__file__).parent / "DATA" / "app.db"


def hash_password(password):
    password_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt()                      # random salt, different every time
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode("utf-8")


def user_exists(username):
    if not USERS_FILE.exists():
        return False
    with open(USERS_FILE, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            saved_name, _ = line.split(",", 1)   # split on the first comma only
            if saved_name == username:
                return True
    return False


def register_user(username, password):
    if not username or not password or "," in username:
        print("Invalid username or password.")
        return False
    if user_exists(username):
        print(f"User '{username}' already exists.")
        return False
    USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(USERS_FILE, "a") as f:
        f.write(f"{username},{hash_password(password)}\n")
    print(f"User '{username}' registered successfully.")
    return True


def is_valid_hash(password, hashed):
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def login_user(username, password):
    if not USERS_FILE.exists():
        return False
    with open(USERS_FILE, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            saved_name, saved_hash = line.split(",", 1)
            if saved_name == username:
                return is_valid_hash(password, saved_hash)
    return False


if __name__ == "__main__":
    register_user("testuser", "Password123")
    print(login_user("testuser", "Password123"))   # True
    print(login_user("testuser", "wrongpass"))     # False
    
   

   