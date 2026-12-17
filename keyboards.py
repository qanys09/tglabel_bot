from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

main_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(text="4 на 1 лист (A4)", callback_data="a4_4"),
            InlineKeyboardButton(text="8 на 1 лист (A4)", callback_data="a4_8"),
            InlineKeyboardButton(text="9 на 1 лист (A4)", callback_data="a4_9")
        ],
        [
            InlineKeyboardButton(text="🖨️ А4 на термопринтер", callback_data="a4_thermal"),
            InlineKeyboardButton(text="🖨️ Термопринтер", callback_data="thermal")
        ],
        [
            InlineKeyboardButton(text="📑 Объединить PDF", callback_data="merge_pdf"),
            InlineKeyboardButton(text="✂️ Разделить", callback_data="split_pdf")
        ],
        [
            InlineKeyboardButton(text="🔍 Проверить коды", callback_data="check_codes"),
            InlineKeyboardButton(text="⚙️ Настройки", callback_data="settings")
        ]
    ]
)