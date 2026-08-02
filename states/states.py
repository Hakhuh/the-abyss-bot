from aiogram.fsm.state import State, StatesGroup

class FSMSupport(StatesGroup):
    in_support = State()

class FSMChat(StatesGroup):
    in_chat = State()
