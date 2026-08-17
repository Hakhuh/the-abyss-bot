from storage.storage import users, tickets
from pathlib import Path
import json
import logging
import os

logger = logging.getLogger(__name__)

path_users = Path(__file__).parent / "users.json"
path_tickets = Path(__file__).parent / "tickets.json"


def atomic_write(path: Path, data):
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def load_database():

    try:
        with open(path_users, 'r', encoding='utf-8') as users_db:
            users.update(json.load(users_db))

    except (FileNotFoundError, json.JSONDecodeError) as e:
        logger.error("error when loading users db\nError: %s", e)

    try:
        with open(path_tickets, 'r', encoding='utf-8') as tickets_db:
            tickets.update(json.load(tickets_db))

    except (FileNotFoundError, json.JSONDecodeError) as e:
        logger.error("error when loading tickets db\nError: %s", e)

def save_database():
    atomic_write(path_users, users)
    atomic_write(path_tickets, tickets)
