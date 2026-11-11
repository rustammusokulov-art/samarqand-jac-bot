"""Dedicated Hub bot. No JAC handlers or customer data are imported."""
import asyncio
import logging
import os
from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, BotCommand

TOKEN = os.environ["BOT_TOKEN"]
HUB = "https://rustam-ai-uz.rustam-musok-4598.chatgpt.site/hub"
CHANNEL = "@rustam_ai_uz"
dp = Dispatcher()

def keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="HABni ochish · Kirill", url=HUB+"?lang=cyrl")],
        [InlineKeyboardButton(text="HABni ochish · Lotin", url=HUB+"?lang=latn")],
        [InlineKeyboardButton(text="Kanalga obuna bo‘lish", url="https://t.me/rustam_ai_uz")],
        [InlineKeyboardButton(text="Obunani tekshirish", callback_data="check_membership")],
    ])

@dp.message(CommandStart())
@dp.message(Command("hub"))
async def welcome(message):
    await message.answer(
        "Rustam | Sun’iy intellekt HAB\n\n"
        "Biznes uchun tayyor promptlar va amaliy namunalar — Kirill va lotinda.\n\n"
        "1. @rustam_ai_uz kanaliga obuna bo‘ling.\n"
        "2. HABni oching va Telegram orqali kiring.\n"
        "3. To‘plamni tanlang va materiallarni oling.",
        reply_markup=keyboard())

@dp.callback_query(F.data == "check_membership")
async def check(query, bot: Bot):
    try:
        m = await bot.get_chat_member(CHANNEL, query.from_user.id)
        active = m.status in ("creator", "administrator", "member") or (
            m.status == "restricted" and getattr(m, "is_member", False))
        await query.answer("Obuna tasdiqlandi. HABni oching." if active else
                           "Avval kanalga obuna bo‘ling.", show_alert=True)
    except Exception:
        await query.answer("Tekshirish hozircha amalga oshmadi. Keyinroq urining.", show_alert=True)

@dp.message()
async def other(message):
    await welcome(message)

async def health(request):
    return web.json_response({"ok": True, "service": "rustam-ai-hub"})

async def main():
    logging.basicConfig(level=logging.INFO)
    bot = Bot(TOKEN)
    await bot.set_my_name(name="Rustam | Sun’iy intellekt HAB")
    await bot.set_my_short_description(short_description="Biznes uchun promptlar va amaliy namunalar. Kirill va lotinda. @rustam_ai_uz")
    await bot.set_my_description(description="Biznesingizda sun’iy intellektdan foydalanish uchun tayyor promptlar, misollar va qadamma-qadam qo‘llanmalar.\n\nMateriallar @rustam_ai_uz kanali obunachilari uchun. HABga Telegram orqali kiring.\n\nKirill va lotin yozuvida.")
    await bot.set_my_commands([BotCommand(command="start", description="HABni ochish"), BotCommand(command="hub", description="Promptlar va namunalar")])
    app = web.Application()
    app.router.add_get("/", health)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", int(os.environ.get("PORT", "8080"))).start()
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types(), handle_signals=True)
    finally:
        await runner.cleanup()
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
