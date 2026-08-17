from storage.storage import tickets_cache, chat_max_msg, users
from utils.utils import new_user
from lexicon.lexicon import LEXICON_RU
from aiogram import BaseMiddleware
from aiogram.exceptions import TelegramBadRequest
from states.states import FSMChat


class IsInDatabase(BaseMiddleware):
    async def __call__(self, handler, event, data):
        user = data.get("event_from_user")
        if user:
            if str(user.id) not in users:
                new_user(user.id)
        return await handler(event, data)


class MaxTicketsMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        if event.data == "new_ticket":
            user = data.get("event_from_user")

            if user.id in tickets_cache:
                tickets = tickets_cache[user.id]

            else:
                tickets_cache[user.id] = 0
                tickets = 1

            
            if tickets >= 3:
                try:
                    await event.message.edit_text(
                        text=LEXICON_RU["cant_create_ticket"],
                        reply_markup=event.message.reply_markup)
                except TelegramBadRequest:
                    await event.answer()
                return
            tickets_cache[user.id] += 1

        return await handler(event, data)            


class MaxMessagesMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        state = data.get("state")
        if state:

            user_state = await state.get_state()
            user = data.get("event_from_user")
            uid = user.id

            if user_state == FSMChat.in_chat:

                if uid in chat_max_msg:
                    messages = chat_max_msg[uid]

                else:
                    chat_max_msg[uid] = 0
                    messages = 1


                if messages >= 10:
                    await event.answer(text=LEXICON_RU["max_msgs"])
                    return
                chat_max_msg[uid] += 1
            
            return await handler(event, data)
            

        
