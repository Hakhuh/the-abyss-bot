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
    new_ticket = str(int(list(tickets.keys())[-1]) + 1) if tickets else "1"
    tickets[new_ticket][uid] = {}
    tickets[new_ticket][uid]["questions"] = []
    tickets[new_ticket][uid]["answers"] = []
    return new_ticket

def get_tickets(uid = None):
    if uid:
        uid = str(uid)
        buttons = {TicketsFactory(user_ticket=str(ticket)).pack(): f"#{ticket}" for ticket in tickets if uid in tickets[ticket]}
        return buttons
    else:
        buttons = {TicketsFactory(user_ticket=str(ticket)).pack(): f"#{ticket}" for ticket in tickets}
        return buttons

async def get_history(ticket_now: str, update, user_type: str):
    uid = [ticket_uid for ticket_uid in tickets[ticket_now].keys()][0]
    questions = tickets[ticket_now][uid]["questions"]
    answers = tickets[ticket_now][uid]["answers"]
    history = questions + answers
    if user_type == "admin":
        await update.message.edit_text(text=f"{LEXICON_RU["show_history"]}\n\n{"\n\n".join(sorted(history))}")
    else:
        await update.answer(text=f"{LEXICON_RU["show_history"]}\n\n{"\n\n".join(sorted(history))}")

        

