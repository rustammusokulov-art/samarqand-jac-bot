from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from database.db import get_user_language
from locales.texts import TEXTS, CAR_MODELS
from keyboards.inline import get_catalog_inline, get_car_detail_inline

router = Router()

@router.message(F.text.in_(["🚗 Автомобиллар каталоги", "🚗 Каталог автомобилей"]))
async def catalog_handler(message: Message):
    lang = await get_user_language(message.from_user.id)
    t = TEXTS[lang]
    await message.answer(t['catalog_title'], reply_markup=get_catalog_inline(lang), parse_mode="Markdown")

@router.callback_query(F.data == "catalog_back")
async def cb_catalog_back(call: CallbackQuery):
    lang = await get_user_language(call.from_user.id)
    t = TEXTS[lang]
    try:
        await call.message.edit_text(t['catalog_title'], reply_markup=get_catalog_inline(lang), parse_mode="Markdown")
    except Exception:
        await call.message.answer(t['catalog_title'], reply_markup=get_catalog_inline(lang), parse_mode="Markdown")
    await call.answer()

@router.callback_query(F.data.startswith("car_view:"))
async def cb_car_view(call: CallbackQuery):
    car_id = call.data.split(":")[1]
    lang = await get_user_language(call.from_user.id)
    
    if car_id in CAR_MODELS:
        car = CAR_MODELS[car_id]
        specs_text = car['specs'].get(lang, car['specs']['uz'])
        image_url = car.get('image', '')
        
        # Embed photo link into text so Telegram shows image preview cleanly
        formatted_text = f"[⁠]({image_url})\n{specs_text}" if image_url else specs_text
        
        try:
            await call.message.edit_text(
                formatted_text,
                reply_markup=get_car_detail_inline(car_id, lang),
                parse_mode="Markdown",
                disable_web_page_preview=False
            )
        except Exception:
            await call.message.answer(
                formatted_text,
                reply_markup=get_car_detail_inline(car_id, lang),
                parse_mode="Markdown",
                disable_web_page_preview=False
            )
    await call.answer()
