from collections import defaultdict
from config.config import load_config
from cachetools import TTLCache

users = defaultdict(dict)
tickets = defaultdict(dict)

config = load_config()
admins = config.bot.admins
admins = [int(admin_id) for admin_id in admins]

tickets_cache = TTLCache(maxsize=500, ttl=3600)
chat_max_msg = TTLCache(maxsize=500, ttl=300)
in_chat = TTLCache(maxsize=500, ttl=60)
online = TTLCache(maxsize=3, ttl=300)