import os
import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand
from aiohttp import web
from config import BOT_TOKEN
from database.db import init_db

# Ensure UTF-8 output on Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

# Handlers
from handlers.start import router as start_router
from handlers.catalog import router as catalog_router
from handlers.test_drive import router as test_drive_router
from handlers.calculator import router as calculator_router
from handlers.contacts import router as contacts_router
from handlers.admin import router as admin_router

logging.basicConfig(level=logging.INFO, stream=sys.stdout)

async def handle_health_check(request):
    return web.Response(text="Samarqand JAC Motors Telegram Bot is running 24/7!")

async def start_health_server():
    try:
        app = web.Application()
        app.router.add_get('/', handle_health_check)
        app.router.add_get('/health', handle_health_check)
        runner = web.AppRunner(app)
        await runner.setup()
        port = int(os.getenv("PORT", 8080))
        site = web.TCPSite(runner, '0.0.0.0', port)
        await site.start()
        print(f"✅ Render Web Service Health Check Server listening on port {port}")
    except Exception as e:
        print(f"Health server note: {e}")

async def set_bot_commands_and_description(bot: Bot):
    try:
        # Set Telegram Menu Commands
        commands = [
            BotCommand(command="start", description="🚀 Асосий меню / Главное меню"),
            BotCommand(command="admin", description="⚙️ Админ панель")
        ]
        await bot.set_my_commands(commands)
        
        # Set Telegram Bot Description
        desc_text = (
            "🚗 Samarqand JAC Motors автосалонининг расмий боти.\n\n"
            "Бу ерда сиз JAC автомобилларининг расмий каталоги (JS8 Pro, T9, T8, M3, M4, RF8, Sunray) билан танишишингиз, "
            "расмий банкларнинг автокредит/лизинг тўловларини ҳисоблашингиз ва тест-драйвга ёзилишингиз мумкин.\n\n"
            "📍 Манзил: Самарқанд-Бухоро шоссеси, 55-уй\n"
            "⏰ Иш вақти: Душанба - Якшанба 09:00 - 20:00 (Дам олиш кунларисиз)\n"
            "📞 Сотув бўлими: +998 (78) 707-50-50\n"
            "🌐 Веб-сайт: https://jacmotors-sam.netlify.app/\n"
            "📸 Instagram: https://www.instagram.com/jacmotors.sam"
        )
        short_desc_text = (
            "Samarqand JAC Motors расмий автосалони боти. Автокаталог, кредит калькулятори ва онлайн тест-драйв."
        )
        await bot.set_my_description(desc_text)
        await bot.set_my_short_description(short_desc_text)
        print("✅ Ботнинг меню буйруқлари ва описания қисми муваффақиятли ўрнатилди!")
    except Exception as e:
        print(f"Commands/Description setting warning: {e}")

async def main():
    if not BOT_TOKEN or "YOUR_TELEGRAM_BOT_TOKEN_HERE" in BOT_TOKEN:
        print("⚠️ ОГОҲЛАНТИРИШ / ВНИМАНИЕ:")
        print("Илтимос, .env файлига BotFather олинган токенни қўйинг (BOT_TOKEN=...)!")
        return

    # Initialize SQLite Database
    await init_db()
    
    # Start HTTP Health Server for Render Web Service Port Binding
    await start_health_server()
    
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    # Set bot commands & description on Telegram
    await set_bot_commands_and_description(bot)

    # Include Routers
    dp.include_router(start_router)
    dp.include_router(catalog_router)
    dp.include_router(test_drive_router)
    dp.include_router(calculator_router)
    dp.include_router(contacts_router)
    dp.include_router(admin_router)

    print("🚀 Samarqand JAC Motors Telegram Boti муваффақиятли ишга тушди!")
    print("Bot is running...")
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("Bot stopped.")
