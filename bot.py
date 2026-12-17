import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from dotenv import load_dotenv
from keyboards import main_keyboard
import pymupdf
from aiogram.types import BufferedInputFile
import zipfile
import io
from aiogram.types import CallbackQuery, ReplyKeyboardRemove
from print_layout import make_a4_4


load_dotenv()

bot = Bot(token=os.environ["BOT_TOKEN"])
dp = Dispatcher()
user_files = {}
user_tasks = {}


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "👋 Добро пожаловать в SmartBot!\n\n"
        "📦 Умный бот для обработки накладных.\n\n"
        "📄 Обработка PDF и ZIP\n"
        "🖨️ Печать в формате А4\n"
        "🏷️ Поддержка термопринтеров\n"
        "🔍 Проверка QR и штрихкодов\n\n"
        "📎 Отправьте файл или выберите действие в меню.",
        reply_markup=ReplyKeyboardRemove()
    )


async def notify_files(message, user_id):
    await asyncio.sleep(2)

    user_tasks.pop(user_id, None)

    files = user_files.get(user_id, [])

    pdf_count = sum(
        f["file_name"].lower().endswith(".pdf")
        for f in files
    )

    zip_count = sum(
        f["file_name"].lower().endswith(".zip")
        for f in files
    )

    await message.answer(
        "✅ Файлы успешно получены!\n\n"
        f"📄 PDF-файлов: {pdf_count}\n"
        f"🗂 ZIP-архивов: {zip_count}\n"
        f"📦 Всего файлов: {len(files)}\n\n"
        "Можете отправить ещё файлы "
        "или выбрать формат печати.",
        reply_markup=main_keyboard
    )


@dp.message(F.document, F.chat.type == "private")
async def receive_file(message: Message):
    document = message.document
    file_name = document.file_name or ""
    user_id = message.from_user.id

    if not file_name.lower().endswith((".pdf", ".zip")):
        await message.answer(
            "❌ Отправьте PDF или ZIP."
        )
        return

    if user_id not in user_files:
        user_files[user_id] = []

    user_files[user_id].append({
        "file_id": document.file_id,
        "file_name": file_name
    })

    if user_id in user_tasks:
        user_tasks[user_id].cancel()

    user_tasks[user_id] = asyncio.create_task(
        notify_files(message, user_id)
    )


def extract_pdfs(data):
    pdf_files = []

    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        entries = [
            file for file in archive.infolist()
            if not file.is_dir()
            and file.filename.lower().endswith(".pdf")
        ]

        if not entries:
            raise ValueError("В архиве нет PDF-файлов.")

        if len(entries) > 200:
            raise ValueError("Слишком много файлов в архиве.")

        if sum(file.file_size for file in entries) > 50 * 1024 * 1024:
            raise ValueError("Архив слишком большой.")

        for file in entries:
            pdf_files.append(archive.read(file))

    return pdf_files


async def merge_pdf(
    message: Message,
    user_id,
    four_per_page=False
    ):
    files = user_files.get(user_id, [])

    if not files:
        await message.answer(
            "❌ Сначала отправьте PDF или ZIP."
        )
        return

    batch = files.copy()

    await message.answer("⏳ Обрабатываю файлы...")

    try:
        pdf_count = 0

        with pymupdf.open() as result:
            for file in batch:
                downloaded = await bot.download(file["file_id"])
                data = downloaded.read()

                if file["file_name"].lower().endswith(".zip"):
                    pdf_files = extract_pdfs(data)
                else:
                    pdf_files = [data]

                for pdf_data in pdf_files:
                    with pymupdf.open(
                        stream=pdf_data,
                        filetype="pdf"
                    ) as pdf:
                        result.insert_pdf(pdf)
                        pdf_count += 1

            if four_per_page:
                data, page_count = make_a4_4(result)
                filename = "SmartBot_A4_4.pdf"
            else:
                data = result.tobytes()
                page_count = len(result)
                filename = "SmartBot_накладные.pdf"

            output = BufferedInputFile(
                data,
                filename=filename
            )

            await message.answer_document(
                output,
                caption=(
                    "✅ Обработка завершена!\n\n"
                    f"📁 Загружено файлов: {len(batch)}\n"
                    f"📄 PDF-документов: {pdf_count}\n"
                    f"📑 Страниц: {page_count}"
                )
            )

        del files[:len(batch)]

    except ValueError as error:
        await message.answer(f"❌ {error}")

    except Exception as error:
        print(error)
        await message.answer(
            "❌ Не удалось обработать файлы."
        )
processing_users = set()


@dp.callback_query(F.data.in_({"merge_pdf", "a4_4"}))
async def merge_callback(callback: CallbackQuery):
    user_id = callback.from_user.id

    if not isinstance(callback.message, Message):
        await callback.answer("Сообщение недоступно.")
        return

    if user_id in processing_users:
        await callback.answer("Файлы уже обрабатываются.")
        return

    processing_users.add(user_id)

    try:
        await callback.answer()
        await merge_pdf(
        callback.message,
        user_id,
        four_per_page=callback.data == "a4_4"
        )   
    finally:
        processing_users.discard(user_id)


@dp.callback_query(F.data.in_({
    "a4_4", "a4_8", "a4_9",
    "a4_thermal", "thermal",
    "split_pdf", "check_codes", "settings"
}))
async def future_features(callback: CallbackQuery):
    await callback.answer(
        "Функция пока в разработке.",
        show_alert=True
    )

async def main():
    print("SmartBot запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())