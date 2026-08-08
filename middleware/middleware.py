from cachetools import TTLCache
from lexicon.lexicon import LEXICON_RU
from aiogram import BaseMiddleware
from aiogram.exceptions import TelegramBadRequest

cache = TTLCache(maxsize=10000, ttl=3600)

class MaxTicketsMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        if event.data == "new_ticket":
            user = data.get("event_from_user")

            if user.id in cache:
                tickets = cache[user.id]

            else:
                cache[user.id] = 0
                tickets = 1

            cache[user.id] += 1

            if tickets >= 3:
                try:
                    await event.message.edit_text(
                        text=LEXICON_RU["cant_create_ticket"],
                        reply_markup=event.message.reply_markup)
                except TelegramBadRequest:
                    await event.answer()
                return

        return await handler(event, data)            

        
