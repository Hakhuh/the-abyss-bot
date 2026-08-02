from storage.storage import users, tickets
from keyboards.keyboards import create_inline_kb
from lexicon.lexicon import LEXICON_RU
from callbacks.callbacks import TicketsFactory

def new_user(uid):
    uid = str(uid)
    if uid not in users:
        pass

def create_new_ticket(uid):
    uid = str(uid)
    new_ticket = str(int(tickets[next(reversed(tickets))]) + 1) if tickets else "1"
    tickets[uid][new_ticket] = {}
    tickets[uid][new_ticket]["questions"] = []
    tickets[uid][new_ticket]["answers"] = []

def get_tickets(uid):
    uid = str(uid)
    buttons = {TicketsFactory(user_ticket=str(ticket)).pack(): f"#{ticket}" for ticket in tickets[uid]}
    return buttons


