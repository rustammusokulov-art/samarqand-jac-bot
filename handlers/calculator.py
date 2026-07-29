from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from database.db import get_user_language
from locales.texts import TEXTS, CAR_MODELS
from keyboards.inline import (
    get_catalog_inline,
    get_calc_bank_inline,
    get_calc_down_inline,
    get_calc_term_inline
)
from utils.calc_logic import calculate_bank_loan, FIXED_24_9_MODELS

router = Router()

@router.message(F.text.in_(["🧮 Кредит калькулятори", "🧮 Кредитный калькулятор"]))
async def calc_start_msg(message: Message):
    lang = await get_user_language(message.from_user.id)
    t = TEXTS[lang]
    await message.answer(t['calc_choose_car'], reply_markup=get_catalog_inline(lang))

@router.callback_query(F.data.startswith("calc_start:"))
async def calc_start_cb(call: CallbackQuery):
    car_id = call.data.split(":")[1]
    lang = await get_user_language(call.from_user.id)
    t = TEXTS[lang]
    
    if car_id in CAR_MODELS:
        if car_id in FIXED_24_9_MODELS:
            # 24.9% fixed rate models skip bank selector or auto-select fixed
            text = (
                "💰 **Бошланғич тўлов фоизини танланг:**\n*(Ушбу модель учун 24.9% йиллик ставка қўлланилади)*"
                if lang == 'uz' else
                "💰 **Выберите процент первоначального взноса:**\n*(Для данной модели применяется годовая ставка 24.9%)*"
            )
            await call.message.edit_text(text, reply_markup=get_calc_down_inline(car_id, bank_key='fixed'), parse_mode="Markdown")
        else:
            text = "🏦 **Кредит/Лизинг олмоқчи бўлган банкни танланг:**" if lang == 'uz' else "🏦 **Выберите банк для расчета кредита/лизинга:**"
            await call.message.edit_text(text, reply_markup=get_calc_bank_inline(car_id), parse_mode="Markdown")
    await call.answer()

@router.callback_query(F.data.startswith("cbank:"))
async def calc_bank_cb(call: CallbackQuery):
    parts = call.data.split(":")
    car_id = parts[1]
    bank_key = parts[2]
    
    lang = await get_user_language(call.from_user.id)
    t = TEXTS[lang]
    
    await call.message.edit_text(t['calc_choose_down'], reply_markup=get_calc_down_inline(car_id, bank_key))
    await call.answer()

@router.callback_query(F.data.startswith("cdown:"))
async def calc_down_cb(call: CallbackQuery):
    parts = call.data.split(":")
    car_id = parts[1]
    bank_key = parts[2]
    down_pct = int(parts[3])
    
    lang = await get_user_language(call.from_user.id)
    t = TEXTS[lang]
    
    await call.message.edit_text(t['calc_choose_term'], reply_markup=get_calc_term_inline(car_id, bank_key, down_pct))
    await call.answer()

@router.callback_query(F.data.startswith("cres:"))
async def calc_res_cb(call: CallbackQuery):
    parts = call.data.split(":")
    car_id = parts[1]
    bank_key = parts[2]
    down_pct = int(parts[3])
    term_months = int(parts[4])
    
    lang = await get_user_language(call.from_user.id)
    
    car = CAR_MODELS.get(car_id)
    if car:
        res = calculate_bank_loan(car_id, car['price_uzs'], bank_key, down_pct, term_months)
        
        disclaimer_uz = "*Эслатма: Тахминий ҳисоб-китоб қилинди, аниқ ҳисоб-китоблар банк ходими томонидан тақдим қилинади.*"
        disclaimer_ru = "*Примечание: Расчет ориентировочный, точные расчеты предоставляются сотрудником банка.*"
        
        if lang == 'uz':
            text = (
                f"🧮 **Автокредит Ҳисоб-Китоби:**\n\n"
                f"🚘 **Автомобиль:** {car['name']}\n"
                f"🏦 **Кредит тури:** {res['bank_name']}\n"
                f"💵 **Расмий Нархи:** {res['price']:,} UZS\n\n"
                f"💳 **Бошланғич тўлов ({res['down_pct']}%):** {res['down_amount']:,} UZS\n"
                f"🏦 **Кредит суммаси:** {res['loan_amount']:,} UZS\n"
                f"📊 **Йиллик ставка:** {res['annual_rate']}%\n"
                f"⏱ **Муддат:** {res['term']} ой\n\n"
                f"📅 **Ойлик тўлов:** ~**{res['monthly_pay']:,} UZS / ой**\n\n"
                f"{disclaimer_uz}"
            )
        else:
            text = (
                f"🧮 **Расчет Автокредита:**\n\n"
                f"🚘 **Автомобиль:** {car['name']}\n"
                f"🏦 **Тип кредита:** {res['bank_name']}\n"
                f"💵 **Официальная Цена:** {res['price']:,} UZS\n\n"
                f"💳 **Первый взнос ({res['down_pct']}%):** {res['down_amount']:,} UZS\n"
                f"🏦 **Сумма кредита:** {res['loan_amount']:,} UZS\n"
                f"📊 **Годовая ставка:** {res['annual_rate']}%\n"
                f"⏱ **Срок:** {res['term']} мес.\n\n"
                f"📅 **Ежемесячный платеж:** ~**{res['monthly_pay']:,} UZS / мес**\n\n"
                f"{disclaimer_ru}"
            )
            
        await call.message.edit_text(text, reply_markup=get_calc_term_inline(car_id, bank_key, down_pct), parse_mode="Markdown")
    await call.answer()
