from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton
)


def main_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🧮 Решить задачу", callback_data="mode_solve"
            ),
            InlineKeyboardButton(
                text="✍️ Написать работу", callback_data="mode_write"
            )
        ],
        [
            InlineKeyboardButton(
                text="📝 Эссе", callback_data="mode_essay"
            ),
            InlineKeyboardButton(
                text="🔍 Антиплагиат", callback_data="mode_check"
            )
        ],
        [
            InlineKeyboardButton(
                text="📋 Конспект", callback_data="mode_summary"
            ),
            InlineKeyboardButton(
                text="🎯 Тесты", callback_data="mode_test"
            )
        ],
        [
            InlineKeyboardButton(
                text="💻 Код", callback_data="mode_code"
            ),
            InlineKeyboardButton(
                text="🌐 Перевод", callback_data="mode_translate"
            )
        ],
        [
            InlineKeyboardButton(
                text="💡 Объясни тему", callback_data="mode_explain"
            ),
            InlineKeyboardButton(
                text="📐 Формулы", callback_data="mode_formula"
            )
        ],
        [
            InlineKeyboardButton(
                text="📑 План работы", callback_data="mode_plan"
            ),
            InlineKeyboardButton(
                text="💬 Свободный вопрос", callback_data="mode_general"
            )
        ],
        [
            InlineKeyboardButton(
                text="👤 Профиль", callback_data="profile"
            ),
            InlineKeyboardButton(
                text="💎 Тарифы", callback_data="tariffs"
            )
        ],
        [
            InlineKeyboardButton(
                text="📚 История", callback_data="history"
            ),
            InlineKeyboardButton(
                text="⭐ Избранное", callback_data="favorites"
            )
        ],
        [
            InlineKeyboardButton(
                text="👥 Реферальная программа", callback_data="referral"
            )
        ],
        [
            InlineKeyboardButton(
                text="🌍 Язык", callback_data="language"
            ),
            InlineKeyboardButton(
                text="❓ Помощь", callback_data="help"
            )
        ]
    ])
    return keyboard


def back_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🔙 Главное меню", callback_data="back_menu"
            )
        ]
    ])
    return keyboard


def after_answer_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="⭐ В избранное", callback_data="save_favorite"
            ),
            InlineKeyboardButton(
                text="🔄 Уточнить", callback_data="followup"
            )
        ],
        [
            InlineKeyboardButton(
                text="🔙 Главное меню", callback_data="back_menu"
            )
        ]
    ])
    return keyboard


def tariffs_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🆓 Бесплатный (текущий)", callback_data="tariff_info_free"
            )
        ],
        [
            InlineKeyboardButton(
                text="⭐ Стандарт — 150 ⭐", callback_data="buy_standard"
            )
        ],
        [
            InlineKeyboardButton(
                text="💎 Премиум — 400 ⭐", callback_data="buy_premium"
            )
        ],
        [
            InlineKeyboardButton(
                text="👑 VIP — 750 ⭐", callback_data="buy_vip"
            )
        ],
        [
            InlineKeyboardButton(
                text="🔙 Назад", callback_data="back_menu"
            )
        ]
    ])
    return keyboard


def language_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru"),
            InlineKeyboardButton(text="🇰🇿 Қазақша", callback_data="lang_kz")
        ],
        [
            InlineKeyboardButton(text="🇺🇿 O'zbek", callback_data="lang_uz"),
            InlineKeyboardButton(text="🇰🇬 Кыргыз", callback_data="lang_kg")
        ],
        [
            InlineKeyboardButton(text="🇺🇦 Українська", callback_data="lang_ua"),
            InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en")
        ],
        [
            InlineKeyboardButton(text="🔙 Назад", callback_data="back_menu")
        ]
    ])
    return keyboard


def confirm_payment(tariff):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="✅ Оплатить звёздами", pay=True
            )
        ],
        [
            InlineKeyboardButton(
                text="🔙 Назад", callback_data="tariffs"
            )
        ]
    ])
    return keyboard


def admin_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📊 Статистика", callback_data="admin_stats"
            ),
            InlineKeyboardButton(
                text="📨 Рассылка", callback_data="admin_broadcast"
            )
        ],
        [
            InlineKeyboardButton(
                text="🔙 Назад", callback_data="back_menu"
            )
        ]
    ])
    return keyboard