from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db import get_total_users_count, get_all_user_ids, get_user_language
from locales.texts import TEXTS
from keyboards.inline import get_admin_inline
from config import ADMIN_ID

router = Router()

class AdminBroadcastFSM(StatesGroup):
    entering_broadcast_text = State()

@router.message(Command("admin"))
async def admin_panel_handler(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
        
    lang = await get_user_language(message.from_user.id)
    t = TEXTS[lang]
    count = await get_total_users_count()
    
    text = f"{t['admin_panel']}\n\n{t['total_users'].format(count=count)}"
    await message.answer(text, reply_markup=get_admin_inline(lang), parse_mode="Markdown")

@router.callback_query(F.data == "admin_broadcast")
async def broadcast_start_cb(call: CallbackQuery, state: FSMContext):
    if call.from_user.id != ADMIN_ID:
        return
        
    lang = await get_user_language(call.from_user.id)
    t = TEXTS[lang]
    
    await state.set_state(AdminBroadcastFSM.entering_broadcast_text)
    await call.message.answer(t['enter_broadcast_msg'])
    await call.answer()

@router.message(AdminBroadcastFSM.entering_broadcast_text)
async def broadcast_send_msg(message: Message, state: FSMContext, bot: Bot):
    if message.from_user.id != ADMIN_ID:
        return
        
    lang = await get_user_language(message.from_user.id)
    t = TEXTS[lang]
    
    user_ids = await get_all_user_ids()
    sent_count = 0
    
    for uid in user_ids:
        try:
            await bot.send_message(uid, message.text, parse_mode="Markdown")
            sent_count += 1
        except Exception:
            pass
            
    await state.clear()
    await message.answer(t['broadcast_sent'].format(count=sent_count))
