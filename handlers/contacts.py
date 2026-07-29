from aiogram import Router, F, Bot
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db import get_user_language, add_callback_request
from locales.texts import TEXTS
from keyboards.reply import get_phone_keyboard, get_main_menu_keyboard
from keyboards.inline import get_contacts_inline
from config import ADMIN_ID
import html

router = Router()

class CallbackFSM(StatesGroup):
    entering_name = State()
    entering_phone = State()
    entering_msg = State()

@router.message(F.text.in_(["📍 Манзил ва контактлар", "📍 Адрес и контакты"]))
async def contacts_handler(message: Message):
    lang = await get_user_language(message.from_user.id)
    t = TEXTS[lang]
    
    # Send text info with direct inline buttons to Website, Instagram, Yandex
    await message.answer(
        t['contacts_info'], 
        reply_markup=get_contacts_inline(lang), 
        parse_mode="Markdown", 
        disable_web_page_preview=True
    )

@router.message(F.text.in_(["📞 Боғланиш / Сўров қолдириш", "📞 Связаться / Заказать звонок"]))
async def callback_start(message: Message, state: FSMContext):
    await state.clear()
    lang = await get_user_language(message.from_user.id)
    t = TEXTS[lang]
    
    await state.set_state(CallbackFSM.entering_name)
    await message.answer(t['call_enter_name'])

@router.message(CallbackFSM.entering_name)
async def callback_name(message: Message, state: FSMContext):
    lang = await get_user_language(message.from_user.id)
    t = TEXTS[lang]
    
    await state.update_data(user_name=message.text.strip())
    await state.set_state(CallbackFSM.entering_phone)
    await message.answer(t['call_enter_phone'], reply_markup=get_phone_keyboard(lang))

@router.message(CallbackFSM.entering_phone)
async def callback_phone(message: Message, state: FSMContext):
    lang = await get_user_language(message.from_user.id)
    t = TEXTS[lang]
    
    phone = ""
    if message.contact:
        phone = message.contact.phone_number
    elif message.text:
        phone = message.text.strip()
        
    if not phone or phone == t['back']:
        await state.clear()
        await message.answer(t['main_menu'], reply_markup=get_main_menu_keyboard(lang))
        return
        
    await state.update_data(phone=phone)
    await state.set_state(CallbackFSM.entering_msg)
    await message.answer(t['call_enter_msg'])

@router.message(CallbackFSM.entering_msg)
async def callback_finish(message: Message, state: FSMContext, bot: Bot):
    lang = await get_user_language(message.from_user.id)
    t = TEXTS[lang]
    
    user_msg = message.text.strip() if message.text else ""
    data = await state.get_data()
    user_id = message.from_user.id
    user_name = data.get('user_name', '')
    phone = data.get('phone', '')
    
    await add_callback_request(user_id, user_name, phone, user_msg)
    
    # Notify Admin safely in HTML
    if ADMIN_ID and ADMIN_ID != 0:
        try:
            username_str = f"@{message.from_user.username}" if message.from_user.username else f"ID: {user_id}"
            admin_msg = (
                f"📞 <b>ЯНГИ ҚАЙТА ҚЎНҒИРОҚ СЎРОВИ! (Samarqand JAC)</b>\n\n"
                f"👤 <b>Исм:</b> {html.escape(user_name)}\n"
                f"📱 <b>Тел:</b> {html.escape(phone)}\n"
                f"💬 <b>Хабар:</b> {html.escape(user_msg or 'Кўрсатилмаган')}\n"
                f"👤 <b>Telegram:</b> {html.escape(username_str)}"
            )
            await bot.send_message(ADMIN_ID, admin_msg, parse_mode="HTML")
        except Exception as e:
            print(f"Failed to notify admin: {e}")
            
    await state.clear()
    await message.answer(t['call_success'], reply_markup=get_main_menu_keyboard(lang))
