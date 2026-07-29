from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from locales.texts import CAR_MODELS, TEXTS
from utils.calc_logic import BANK_RATES

def get_catalog_inline(lang: str = 'uz') -> InlineKeyboardMarkup:
    t = TEXTS.get(lang, TEXTS['uz'])
    buttons = []
    for model_id, model in CAR_MODELS.items():
        buttons.append([InlineKeyboardButton(text=f"🚘 {model['name']} ({model['type']})", callback_data=f"car_view:{model_id}")])
    buttons.append([InlineKeyboardButton(text=t['main_menu_btn'], callback_data="main_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_car_detail_inline(car_id: str, lang: str = 'uz') -> InlineKeyboardMarkup:
    t = TEXTS.get(lang, TEXTS['uz'])
    buttons = [
        [InlineKeyboardButton(text=t['btn_book_td'], callback_data=f"td_start:{car_id}")],
        [InlineKeyboardButton(text=t['btn_calc_this'], callback_data=f"calc_start:{car_id}")],
        [InlineKeyboardButton(text="🌐 Веб-сайтда кўриш", url="https://jacmotors-sam.netlify.app/")],
        [InlineKeyboardButton(text=t['back'], callback_data="catalog_back")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_contacts_inline(lang: str = 'uz') -> InlineKeyboardMarkup:
    t = TEXTS.get(lang, TEXTS['uz'])
    buttons = [
        [InlineKeyboardButton(text="🌐 Расмий веб-сайтни очиш", url="https://jacmotors-sam.netlify.app/")],
        [InlineKeyboardButton(text="📸 Instagram саҳифамиз", url="https://www.instagram.com/jacmotors.sam?igsh=MWNjdHIwcXY3YnJoeg==")],
        [InlineKeyboardButton(text="🗺 Яндекс Навигаторда очиш", url="https://yandex.uz/navi/?text=Samarqand+Jac+Motors")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_calc_bank_inline(car_id: str) -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="🏦 Orient Finance Bank (OFB)", callback_data=f"cbank:{car_id}:ofb")],
        [InlineKeyboardButton(text="🏦 ApexBank", callback_data=f"cbank:{car_id}:apex")],
        [InlineKeyboardButton(text="🏦 Kapitalbank", callback_data=f"cbank:{car_id}:kapital")],
        [InlineKeyboardButton(text="🏦 SQB Bank", callback_data=f"cbank:{car_id}:sqb")],
        [InlineKeyboardButton(text="🏦 Hamkorbank (Расмий даромад)", callback_data=f"cbank:{car_id}:hamkor_official")],
        [InlineKeyboardButton(text="🏦 Hamkorbank (Норасмий даромад)", callback_data=f"cbank:{car_id}:hamkor_unofficial")],
        [InlineKeyboardButton(text="⬅️ Орқага / Назад", callback_data=f"car_view:{car_id}")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_calc_down_inline(car_id: str, bank_key: str = 'fixed') -> InlineKeyboardMarkup:
    downs = [20, 25, 30, 40, 50]
    row = []
    buttons = []
    for d in downs:
        row.append(InlineKeyboardButton(text=f"{d}%", callback_data=f"cdown:{car_id}:{bank_key}:{d}"))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
        
    buttons.append([InlineKeyboardButton(text="⬅️ Орқага / Назад", callback_data=f"calc_start:{car_id}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_calc_term_inline(car_id: str, bank_key: str, down_pct: int) -> InlineKeyboardMarkup:
    if bank_key == 'fixed':
        terms = [12, 24, 36, 48, 60]
    else:
        bank_info = BANK_RATES.get(bank_key, BANK_RATES['ofb'])
        rates_dict = bank_info['rates']
        available_downs = sorted(rates_dict.keys())
        closest_down = available_downs[0]
        for d in available_downs:
            if down_pct >= d:
                closest_down = d
        terms = sorted(rates_dict[closest_down].keys())
    
    row = []
    buttons = []
    for t in terms:
        row.append(InlineKeyboardButton(text=f"{t} ой / мес", callback_data=f"cres:{car_id}:{bank_key}:{down_pct}:{t}"))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
        
    buttons.append([InlineKeyboardButton(text="⬅️ Орқага / Назад", callback_data=f"cbank:{car_id}:{bank_key}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_confirm_inline(lang: str = 'uz') -> InlineKeyboardMarkup:
    t = TEXTS.get(lang, TEXTS['uz'])
    buttons = [
        [
            InlineKeyboardButton(text=t['confirm_yes'], callback_data="td_confirm_yes"),
            InlineKeyboardButton(text=t['confirm_no'], callback_data="td_confirm_no"),
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_admin_inline(lang: str = 'uz') -> InlineKeyboardMarkup:
    t = TEXTS.get(lang, TEXTS['uz'])
    buttons = [
        [InlineKeyboardButton(text=t['btn_broadcast'], callback_data="admin_broadcast")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)
