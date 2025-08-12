from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def mark(new_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="👍 Like",
                callback_data=f"like_{new_id}"
            ),
            
            InlineKeyboardButton(
                text="👎 Dislike",
                callback_data=f"dislike_{new_id}"
            )
        ]
    ])