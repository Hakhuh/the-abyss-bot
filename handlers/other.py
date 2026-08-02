from aiogram import Router
from lexicon.lexicon import LEXICON_RU
router = Router()

@router.message()
async def any_other_message(message):
    await message.reply(text=LEXICON_RU["DUND"])
