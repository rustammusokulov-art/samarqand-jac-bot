from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from database.db import get_user_language, set_user_language
from locales.texts import TEXTS
from keyboards.reply import get_language_keyboard, get_main_menu_keyboard

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    user_id = message.from_user.id
    username = message.from_user.username or ""
    full_name = message.from_user.full_name or ""
    
    # Save initial user language if not set
    await set_user_language(user_id, 'uz', username, full_name)
    
    msg_text = f"{TEXTS['uz']['welcome']}\n\n---\n\n{TEXTS['ru']['welcome']}\n\n{TEXTS['uz']['choose_lang']}"
    await message.answer(msg_text, reply_markup=get_language_keyboard(), parse_mode="Markdown")

@router.message(F.text.in_(["🇺🇿 Ўзбекча", "🇷🇺 Русский"]))
async def set_language_handler(message: Message):
    user_id = message.from_user.id
    username = message.from_user.username or ""
    full_name = message.from_user.full_name or ""
    
    lang = 'uz' if "Ўзбекча" in message.text else 'ru'
    await set_user_language(user_id, lang, username, full_name)
    
    t = TEXTS[lang]
    await message.answer(t['main_menu'], reply_markup=get_main_menu_keyboard(lang), parse_mode="Markdown")

@router.message(F.text.in_(["⚙️ Созламалар (Тилни ўзгартириш)", "⚙️ Настройки (Сменить язык)"]))
async def settings_handler(message: Message):
    lang = await get_user_language(message.from_user.id)
    t = TEXTS[lang]
    await message.answer(t['choose_lang'], reply_markup=get_language_keyboard())

@router.callback_query(F.data == "main_menu")
async def cb_main_menu(call: CallbackQuery):
    lang = await get_user_language(call.from_user.id)
    t = TEXTS[lang]
    await call.message.answer(t['main_menu'], reply_markup=get_main_menu_keyboard(lang))
    await call.answer()
