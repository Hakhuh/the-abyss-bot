from aiogram import BaseMiddleware
from cachetools import TTLCache
from lexicon.lexicon import LEXICON_RU

cache = TTLCache(maxsize=10000, ttl=20*60)

class MaxTicketsMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        if event.data == "new_ticket":
            user = data.get("event_from_user")

            if user.id in cache:
                await event.message.answer(text=LEXICON_RU["cant_create_ticket"])
                return

            cache[user.id] = True

        await handler(event, data)            

        
