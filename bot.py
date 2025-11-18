import asyncio
import json
from pathlib import Path
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import BOT_TOKEN, WEBAPP_URL, ADMIN_ID

bot = Bot(BOT_TOKEN)
dp = Dispatcher()
DB_PATH = Path("db.json")


def load_db():
    if not DB_PATH.exists():
        return {}
    return json.loads(DB_PATH.read_text(encoding="utf-8"))


def save_db(data):
    DB_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )


# === /start ===
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    kb = InlineKeyboardBuilder()
    kb.button(
        text="Открыть курс (Mini App)",
        web_app=types.WebAppInfo(url=WEBAPP_URL + f"?tg_id={message.from_user.id}")
    )

    await message.answer(
        "Привет! 👋 Это бот курса.\nНажми кнопку ниже, чтобы открыть мини-приложение:",
        reply_markup=kb.as_markup()
    )

    await message.answer("Если вы оплатили курс — отправьте сюда чек 📸")


# === Приём чеков ===
@dp.message(F.photo | F.document)
async def handle_receipt(message: types.Message):
    user_id = message.from_user.id
    username = message.from_user.username

    await bot.send_message(
        ADMIN_ID,
        f"Пользователь {user_id} (@{username}) отправил чек:"
    )
    await message.forward(ADMIN_ID)

    await message.answer("Спасибо! 🙌 Чек отправлен администратору.")


# === /approve <tg_id> ===
@dp.message(Command("approve"))
async def approve_user(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return

    parts = message.text.split()
    if len(parts) != 2:
        await message.answer("Использование: /approve <tg_id>")
        return

    tg_id = parts[1]

    db = load_db()
    db[tg_id] = {"has_access": True}
    save_db(db)

    await message.answer(f"✅ Доступ открыт для пользователя {tg_id}!")

    try:
        await bot.send_message(int(tg_id), "🎉 Ваш доступ к курсу открыт!")
    except:
        pass


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
