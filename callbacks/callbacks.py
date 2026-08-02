from aiogram.filters.callback_data import CallbackData

class TicketsFactory(CallbackData, prefix="ticket", sep="_"):
    user_ticket: str