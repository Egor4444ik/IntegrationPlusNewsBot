from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from bot.templates.messages import create_user_error, welcome_message
from db.user.dao import UserDAO
from bot.kb.reply import main_actions_kb
    
router = Router()


@router.message(CommandStart())
async def handle_start(message: Message):
    
    tg_id = message.from_user.id
    user = await UserDAO.find_one_or_none(tg_id=tg_id)

    await message.answer(welcome_message(), reply_markup=main_actions_kb)

    if not user:
        added_user = await UserDAO.add(tg_id=message.from_user.id)
        if not added_user:
            return await message.answer(create_user_error())

        user = await UserDAO.find_one_or_none(id=added_user.id)
        if not user:
            return await message.answer(create_user_error())