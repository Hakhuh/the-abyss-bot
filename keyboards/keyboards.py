from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from lexicon.lexicon import LEXICON_BUTTONS


def create_inline_kb(width: int,
                     *args: str,
                     last_btn: str | None = None,
                     last_btn_callback: str = "last_btn",
                     **kwargs: str
                     ) -> InlineKeyboardMarkup:
    
    kb_builder = InlineKeyboardBuilder()
    buttons: list[InlineKeyboardButton] = []

    if args:
        for button in args:
            buttons.append(InlineKeyboardButton(
                text=LEXICON_BUTTONS[button] if button in LEXICON_BUTTONS else button,
                callback_data=button
            ))
    if kwargs:
        for button, text in kwargs.items():
            buttons.append(InlineKeyboardButton(
                text=text,
                callback_data=button))

    kb_builder.row(*buttons, width=width)

    if last_btn:
        kb_builder.row(InlineKeyboardButton(
            text=last_btn,
            callback_data=last_btn_callback
        ))

    return kb_builder.as_markup()


tickets_kb = create_inline_kb(2, new_ticket="Создать новый тикет", my_tickets="Мои тикеты")

main_kb = create_inline_kb(2, support="Поддержка")


