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
        [InlineKeyboardButton(text="ХАБни очиш · Kirill", url=HUB+"?lang=cyrl")],
        [InlineKeyboardButton(text="HABni ochish · Lotin", url=HUB+"?lang=latn")],
        [InlineKeyboardButton(text="Каналга обуна бўлиш", url="https://t.me/rustam_ai_uz")],
        [InlineKeyboardButton(text="Обунани текшириш", callback_data="check_membership")],
    ])

@dp.message(CommandStart())
@dp.message(Command("hub"))
async def welcome(message):
    await message.answer(
        "Рустам | Сунъий интеллект ХАБ\n\n"
        "Бизнес учун тайёр промптлар ва амалий намуналар — кирилл ва лотинда.\n\n"
        "1. @rustam_ai_uz каналига обуна бўлинг.\n"
        "2. ХАБни очинг ва Telegram орқали киринг.\n"
        "3. Тўпламни танланг ва материалларни олинг.",
        reply_markup=keyboard())

@dp.callback_query(F.data == "check_membership")
async def check(query, bot: Bot):
    try:
        m = await bot.get_chat_member(CHANNEL, query.from_user.id)
        active = m.status in ("creator", "administrator", "member") or (
            m.status == "restricted" and getattr(m, "is_member", False))
        await query.answer("Обуна тасдиқланди. ХАБни очинг." if active else
                           "Аввал каналга обуна бўлинг.", show_alert=True)
    except Exception:
        await query.answer("Текшириш ҳозирча амалга ошмади. Кейинроқ урининг.", show_alert=True)

@dp.message()
async def other(message):
    await welcome(message)

async def health(request):
    return web.json_response({"ok": True, "service": "rustam-ai-hub"})

async def main():
    logging.basicConfig(level=logging.INFO)
    bot = Bot(TOKEN)
    await bot.set_my_name(name="Рустам | Сунъий интеллект ХАБ")
    await bot.set_my_short_description(short_description="Бизнес учун промптлар ва амалий намуналар. Кирилл ва лотинда. @rustam_ai_uz")
    await bot.set_my_description(description="Бизнесингизда сунъий интеллектдан фойдаланиш учун тайёр промптлар, мисоллар ва қадамма-қадам қўлланмалар.\n\nМатериаллар @rustam_ai_uz канали обуначилари учун. ХАБга Telegram орқали киринг.\n\nКирилл ва лотин ёзувида.")
    await bot.set_my_commands([BotCommand(command="start", description="ХАБни очиш"), BotCommand(command="hub", description="Промптлар ва намуналар")])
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
