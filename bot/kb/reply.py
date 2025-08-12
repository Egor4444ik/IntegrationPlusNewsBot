from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


main_actions_kb = ReplyKeyboardMarkup(
    keyboard=[
        [(KeyboardButton(text="📬 News"))]
    ],
    resize_keyboard=True,
)
