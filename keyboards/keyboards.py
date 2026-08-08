from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, BotCommand
from aiogram.utils.keyboard import InlineKeyboardBuilder
from utils.utils import get_online

def create_inline_kb(width: int,
                     *args: str,
                     **kwargs: str
                     ) -> InlineKeyboardMarkup:

    last_btns = {}
    kb_builder = InlineKeyboardBuilder()
    buttons: list[InlineKeyboardButton] = []

    if args:
        for button in args:
            buttons.append(InlineKeyboardButton(
                text=button,
                callback_data=button
            ))
    if kwargs:
        for button, text in kwargs.items():
            if not (button.startswith("last_btn") or button.startswith("last_btn_callback")): 
                buttons.append(InlineKeyboardButton(
                    text=text,
                    callback_data=button))
            else:
                if not button.startswith("last_btn_callback"):
                    last_btns[text] = None
                else:
                    for lb_text in last_btns.copy():
                        if last_btns[lb_text]:
                            continue
                        else:
                            last_btns[lb_text] = text
        

    kb_builder.row(*buttons, width=width)

    if last_btns:
        for text, button in last_btns.items():
            kb_builder.row(InlineKeyboardButton(
                text=text,
                callback_data=button
                ))

    return kb_builder.as_markup()


tickets_kb = create_inline_kb(2, new_ticket="Создать новый тикет", my_tickets="Мои тикеты", start="Назад")

async def get_main_kb():
    online = await get_online()
    return create_inline_kb(2, support="Поддержка", chat="Чат с игроками на сервере", last_btn1=f"Онлайн: {online}", last_btn_callback1="online")

menu = [
    BotCommand(command="/start",
               description="Перезапуск бота (НЕ СРАБОТАЕТ ЕСЛИ ВЫ В ЧАТЕ С ПОДДЕРЖКОЙ)"),
    BotCommand(command="/leave",
               description="Выйти из поддержки (РАБОТАЕТ ТОЛЬКО ВНУТРИ ЧАТА С ПОДДЕРЖКОЙ)"),
    BotCommand(command="/history",
               description="Просмотреть историю сообщений с поддержкой (РАБОТАЕТ ТОЛЬКО ВНУТРИ ЧАТА С ПОДДЕРЖКОЙ)")
    ]
