from collections import defaultdict
from config.config import load_config

users = defaultdict(dict)
tickets = defaultdict(dict)
in_chat = set()

config = load_config()
admins = config.bot.admins
admins = [int(admin_id) for admin_id in admins]