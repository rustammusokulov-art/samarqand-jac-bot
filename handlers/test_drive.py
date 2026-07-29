from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db import get_user_language, add_test_drive_lead
from locales.texts import TEXTS, CAR_MODELS
from keyboards.inline import get_catalog_inline, get_confirm_inline
from keyboards.reply import get_phone_keyboard, get_main_menu_keyboard
from config import ADMIN_ID
import html

router = Router()

class TestDriveFSM(StatesGroup):
    choosing_car = State()
    entering_name = State()
    entering_phone = State()
    entering_date = State()
    confirming = State()

@router.message(F.text.in_(["🚘 Тест-драйвга ёзилиш", "🚘 Запись на тест-драйв", "🧪 Тест-драйвга ёзилиш", "🧪 Запись на тест-драйв"]))
async def test_drive_start_msg(message: Message, state: FSMContext):
    await state.clear()
    lang = await get_user_language(message.from_user.id)
    t = TEXTS[lang]
    await state.set_state(TestDriveFSM.choosing_car)
    await message.answer(t['td_choose_car'], reply_markup=get_catalog_inline(lang))

@router.callback_query(F.data.startswith("td_start:"))
async def test_drive_start_cb(call: CallbackQuery, state: FSMContext):
    car_id = call.data.split(":")[1]
    lang = await get_user_language(call.from_user.id)
    t = TEXTS[lang]
    
    car_name = CAR_MODELS.get(car_id, {}).get('name', car_id)
    await state.update_data(car_id=car_id, car_name=car_name)
    
    await state.set_state(TestDriveFSM.entering_name)
    await call.message.answer(t['td_enter_name'])
    await call.answer()

@router.callback_query(F.data.startswith("car_view:"), TestDriveFSM.choosing_car)
async def test_drive_car_chosen(call: CallbackQuery, state: FSMContext):
    car_id = call.data.split(":")[1]
    lang = await get_user_language(call.from_user.id)
    t = TEXTS[lang]
    
    car_name = CAR_MODELS.get(car_id, {}).get('name', car_id)
    await state.update_data(car_id=car_id, car_name=car_name)
    
    await state.set_state(TestDriveFSM.entering_name)
    await call.message.answer(t['td_enter_name'])
    await call.answer()

@router.message(TestDriveFSM.entering_name)
async def test_drive_name(message: Message, state: FSMContext):
    lang = await get_user_language(message.from_user.id)
    t = TEXTS[lang]
    
    await state.update_data(user_name=message.text.strip())
    await state.set_state(TestDriveFSM.entering_phone)
    await message.answer(t['td_enter_phone'], reply_markup=get_phone_keyboard(lang))

@router.message(TestDriveFSM.entering_phone)
async def test_drive_phone(message: Message, state: FSMContext):
    lang = await get_user_language(message.from_user.id)
    t = TEXTS[lang]
    
    phone = ""
    if message.contact:
        phone = message.contact.phone_number
    elif message.text:
        phone = message.text.strip()
        
    if not phone or phone == t['back']:
        await state.clear()
        await message.answer(t['td_cancelled'], reply_markup=get_main_menu_keyboard(lang))
        return
        
    await state.update_data(phone=phone)
    await state.set_state(TestDriveFSM.entering_date)
    await message.answer(t['td_enter_date'])

@router.message(TestDriveFSM.entering_date)
async def test_drive_date(message: Message, state: FSMContext):
    lang = await get_user_language(message.from_user.id)
    t = TEXTS[lang]
    
    date_text = message.text.strip()
    await state.update_data(preferred_date=date_text)
    
    data = await state.get_data()
    confirm_text = t['td_confirm'].format(
        car=data.get('car_name', ''),
        name=data.get('user_name', ''),
        phone=data.get('phone', ''),
        date=data.get('preferred_date', '')
    )
    
    await state.set_state(TestDriveFSM.confirming)
    await message.answer(confirm_text, reply_markup=get_confirm_inline(lang), parse_mode="Markdown")

@router.callback_query(F.data == "td_confirm_yes", TestDriveFSM.confirming)
async def test_drive_confirm(call: CallbackQuery, state: FSMContext, bot: Bot):
    lang = await get_user_language(call.from_user.id)
    t = TEXTS[lang]
    
    data = await state.get_data()
    user_id = call.from_user.id
    car_name = data.get('car_name', '')
    user_name = data.get('user_name', '')
    phone = data.get('phone', '')
    preferred_date = data.get('preferred_date', '')
    
    # Save lead
    await add_test_drive_lead(user_id, car_name, user_name, phone, preferred_date)
    
    # Notify Admin safely in HTML
    if ADMIN_ID and ADMIN_ID != 0:
        try:
            username_str = f"@{call.from_user.username}" if call.from_user.username else f"ID: {user_id}"
            admin_msg = (
                f"🚨 <b>ЯНГИ ТЕСТ-ДРАЙВ СЎРОВИ! (Samarqand JAC)</b>\n\n"
                f"🚘 <b>Модель:</b> {html.escape(car_name)}\n"
                f"👤 <b>Исм:</b> {html.escape(user_name)}\n"
                f"📱 <b>Тел:</b> {html.escape(phone)}\n"
                f"📅 <b>Сана/Вақт:</b> {html.escape(preferred_date)}\n"
                f"👤 <b>Telegram:</b> {html.escape(username_str)}"
            )
            await bot.send_message(ADMIN_ID, admin_msg, parse_mode="HTML")
        except Exception as e:
            print(f"Failed to notify admin: {e}")
            
    await state.clear()
    await call.message.edit_text(t['td_success'])
    await call.message.answer(t['main_menu'], reply_markup=get_main_menu_keyboard(lang))
    await call.answer()

@router.callback_query(F.data == "td_confirm_no", TestDriveFSM.confirming)
async def test_drive_cancel(call: CallbackQuery, state: FSMContext):
    lang = await get_user_language(call.from_user.id)
    t = TEXTS[lang]
    
    await state.clear()
    await call.message.edit_text(t['td_cancelled'])
    await call.message.answer(t['main_menu'], reply_markup=get_main_menu_keyboard(lang))
    await call.answer()
