from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [
            KeyboardButton(text="📄 Формат А4"),
            KeyboardButton(text="🏷️ Термопринтер")
        ],
        [
            KeyboardButton(text="📑 Объединить PDF"),
            KeyboardButton(text="✂️ Разделить накладные")
        ],
        [
            KeyboardButton(text="🔍 Проверить коды"),
            KeyboardButton(text="⚙️ Настройки")
        ],
        [
            KeyboardButton(text="📖 Инструкция"),
            KeyboardButton(text="🌐 Язык")
        ]
    ],
    resize_keyboard=True
)