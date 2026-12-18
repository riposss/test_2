from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def task_buttons(task_id: int):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Выполнить ✅", callback_data=f"done_{task_id}")]
    ])