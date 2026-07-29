from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from locales.texts import TEXTS

def get_language_keyboard() -> ReplyKeyboardMarkup:
    kb = [
        [KeyboardButton(text="🇺🇿 Ўзбекча"), KeyboardButton(text="🇷🇺 Русский")]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

def get_main_menu_keyboard(lang: str = 'uz') -> ReplyKeyboardMarkup:
    t = TEXTS.get(lang, TEXTS['uz'])
    kb = [
        [KeyboardButton(text=t['btn_catalog']), KeyboardButton(text=t['btn_test_drive'])],
        [KeyboardButton(text=t['btn_calc']), KeyboardButton(text=t['btn_contacts'])],
        [KeyboardButton(text=t['btn_callback']), KeyboardButton(text=t['btn_settings'])]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

def get_phone_keyboard(lang: str = 'uz') -> ReplyKeyboardMarkup:
    t = TEXTS.get(lang, TEXTS['uz'])
    kb = [
        [KeyboardButton(text=t['send_phone_btn'], request_contact=True)],
        [KeyboardButton(text=t['back'])]
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)
