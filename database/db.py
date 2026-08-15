import json
from storage.storage import users, tickets
from pathlib import Path

path_users = Path(__file__).parent / "users.json"
path_tickets = Path(__file__).parent / "tickets.json"

def load_database():
    try:
        with open(path_users, 'r', encoding='utf-8') as users_db:
            users.update(json.load(users_db))
    except FileNotFoundError, json.JSONDecodeError:
        pass
    try:
        with open(path_tickets, 'r', encoding='utf-8') as tickets_db:
            tickets.update(json.load(tickets_db))
    except FileNotFoundError, json.JSONDecodeError:
        pass

def save_database():
    with open(path_users, 'w', encoding='utf-8') as users_db:
        json.dump(users, users_db)
    with open(path_tickets, 'w', encoding='utf-8') as tickets_db:
            json.dump(tickets, tickets_db)
