import json
from storage.storage import users
from pathlib import Path

path = Path(__file__).parent / "users.json"

def load_database():
    try:
        with open(path, 'r', encoding='utf-8') as users_db:
            users.update(json.load(users_db))
    except FileNotFoundError, json.JSONDecodeError:
        pass

def save_database():
    with open(path, 'w', encoding='utf-8') as users_db:
        json.dump(users, users_db)
