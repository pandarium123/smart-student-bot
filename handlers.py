from aiogram import Router, F, Bot
from aiogram.types import (
    Message, CallbackQuery,
    LabeledPrice, PreCheckoutQuery
)
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime, timedelta

from config import ADMIN_ID, PRICES
from database import (
    add_user, get_user, update_requests,
    get_user_requests, get_total_users,
    save_history, get_history,
    save_favorite, get_favorites, delete_favorite,
    set_tariff, save_payment,
    add_referral_bonus, use_bonus_request,
    set_language, get_stats, get_all_users
)
from keyboards import (
    main_menu, back_menu, after_answer_menu,
    tariffs_menu, language_menu, confirm_payment,
    admin_menu
)
from ai_helper import ask_ai

router = Router()

DAILY_LIMITS = {
    "free": 5,
    "standard": 50,
    "premium": 500,
    "vip": 999999
}

ALL_MODES = [
    "solve", "write", "essay", "check", "summary",
    "test", "code", "translate", "explain", "formula",
    "plan", "general"
]


class UserState(StatesGroup):
    waiting_for_question = State()
    waiting_for_followup = State()
    waiting_for_broadcast = State()


# ==================== СТАРТ ====================

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()

    # Проверяем реферальную ссылку
    args = message.text.split()
    referral_by = 0
    if len(args) > 1:
        try:
            referral_by = int(args[1])
            if referral_by != message.from_user.id:
                await add_referral_bonus(referral_by)
        except ValueError:
            pass

    await add_user(
        message.from_user.id,
        message.from_user.username,
        message.from_user.first_name,
        referral_by
    )

    welcome = (
        f"👋 Привет, **{message.from_user.first_name}**!\n\n"
        f"Я — **Умный Студент** 🎓\n"
        f"Самый продвинутый AI помощник для учёбы\n\n"
        f"🧮 Решаю задачи пошагово\n"
        f"✍️ Пишу рефераты, курсовые, эссе\n"
        f"🔍 Повышаю уникальность текста\n"
        f"📝 Готовлю к ЕНТ / ЕГЭ / НМТ / ОРТ\n"
        f"📋 Делаю конспекты\n"
        f"💻 Помогаю с кодом\n"
        f"🌐 Перевожу тексты\n"
        f"💡 Объясняю сложные темы просто\n\n"
        f"Выбери что тебе нужно 👇"
    )

    await message.answer(
        welcome,
        parse_mode="Markdown",
        reply_markup=main_menu()
    )


# ==================== НАВИГАЦИЯ ====================

@router.callback_query(F.data == "back_menu")
async def back_to_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "🏠 **Главное меню**\n\nВыбери что нужно 👇",
        parse_mode="Markdown",
        reply_markup=main_menu()
    )


# ==================== ВЫБОР РЕЖИМА ====================

@router.callback_query(F.data.startswith("mode_"))
async def choose_mode(callback: CallbackQuery, state: FSMContext):
    mode = callback.data.replace("mode_", "")

    texts = {
        "solve": "🧮 **Решение задачи**\n\nОтправь задачу текстом или фото:",
        "write": "✍️ **Написание работы**\n\nНапиши тему и тип работы "
                 "(реферат/курсовая/диплом):",
        "essay": "📝 **Эссе**\n\nНапиши тему эссе:",
        "check": "🔍 **Антиплагиат**\n\nОтправь текст для повышения "
                 "уникальности:",
        "summary": "📋 **Конспект**\n\nОтправь материал для конспекта:",
        "test": "🎯 **Тесты**\n\nНапиши тему и предмет:",
        "code": "💻 **Код**\n\nОпиши задачу и язык программирования:",
        "translate": "🌐 **Перевод**\n\nОтправь текст и укажи на какой язык:",
        "explain": "💡 **Объяснение темы**\n\nНапиши тему которую не понимаешь:",
        "formula": "📐 **Формулы**\n\nНапиши тему или предмет:",
        "plan": "📑 **План работы**\n\nНапиши тему и тип работы:",
        "general": "💬 **Свободный вопрос**\n\nЗадай любой вопрос:"
    }

    await state.set_state(UserState.waiting_for_question)
    await state.update_data(current_mode=mode)

    await callback.message.edit_text(
        texts.get(mode, "Отправь свой вопрос:"),
        parse_mode="Markdown",
        reply_markup=back_menu()
    )


# ==================== ОБРАБОТКА ВОПРОСА ====================

@router.message(UserState.waiting_for_question)
async def process_question(message: Message, state: FSMContext):
    # Проверяем лимит
    user_data = await get_user_requests(message.from_user.id)

    if user_data:
        requests_today, tariff, bonus = user_data
        limit = DAILY_LIMITS.get(tariff, 5)

        if requests_today >= limit and bonus <= 0:
            await message.answer(
                "⚠️ **Лимит запросов на сегодня исчерпан!**\n\n"
                f"Твой тариф: {tariff}\n"
                f"Лимит: {limit} запросов в день\n\n"
                "💡 Пригласи друга и получи +3 запроса!\n"
                "Или обнови тариф 👇",
                parse_mode="Markdown",
                reply_markup=tariffs_menu()
            )
            return

        # Используем бонусный запрос если лимит исчерпан
        if requests_today >= limit and bonus > 0:
            await use_bonus_request(message.from_user.id)

    # Показываем что думаем
    thinking = await message.answer("🤔 Анализирую запрос...")

    # Получаем режим
    data = await state.get_data()
    mode = data.get("current_mode", "general")

    # Спрашиваем AI
    answer = await ask_ai(message.text, mode)

    # Обновляем счётчик
    await update_requests(message.from_user.id)

    # Сохраняем историю
    await save_history(message.from_user.id, mode, message.text, answer)

    # Сохраняем для избранного
    await state.update_data(
        last_question=message.text,
        last_answer=answer
    )

    # Удаляем "думаю"
    await thinking.delete()

    # Отправляем ответ
    if len(answer) > 4000:
        parts = [answer[i:i + 4000] for i in range(0, len(answer), 4000)]
        for i, part in enumerate(parts):
            if i == len(parts) - 1:
                await message.answer(part, reply_markup=after_answer_menu())
            else:
                await message.answer(part)
    else:
        await message.answer(answer, reply_markup=after_answer_menu())


# ==================== УТОЧНЯЮЩИЙ ВОПРОС ====================

@router.callback_query(F.data == "followup")
async def followup_question(callback: CallbackQuery, state: FSMContext):
    await state.set_state(UserState.waiting_for_followup)
    await callback.message.edit_text(
        "🔄 **Уточни свой вопрос**\n\n"
        "Напиши что именно уточнить или дополнить:",
        parse_mode="Markdown",
        reply_markup=back_menu()
    )


@router.message(UserState.waiting_for_followup)
async def process_followup(message: Message, state: FSMContext):
    data = await state.get_data()
    prev_question = data.get("last_question", "")
    prev_answer = data.get("last_answer", "")

    context = (
        f"Предыдущий вопрос: {prev_question}\n"
        f"Предыдущий ответ: {prev_answer}\n\n"
        f"Уточнение: {message.text}"
    )

    thinking = await message.answer("🤔 Уточняю...")

    answer = await ask_ai(context, "general")

    await update_requests(message.from_user.id)
    await save_history(
        message.from_user.id, "followup", message.text, answer
    )

    await state.update_data(
        last_question=message.text,
        last_answer=answer
    )

    await thinking.delete()

    if len(answer) > 4000:
        parts = [answer[i:i + 4000] for i in range(0, len(answer), 4000)]
        for i, part in enumerate(parts):
            if i == len(parts) - 1:
                await message.answer(part, reply_markup=after_answer_menu())
            else:
                await message.answer(part)
    else:
        await message.answer(answer, reply_markup=after_answer_menu())


# ==================== ИЗБРАННОЕ ====================

@router.callback_query(F.data == "save_favorite")
async def save_to_favorites(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    question = data.get("last_question", "")
    answer = data.get("last_answer", "")

    if question and answer:
        await save_favorite(callback.from_user.id, question, answer)
        await callback.answer("⭐ Сохранено в избранное!", show_alert=True)
    else:
        await callback.answer("❌ Нечего сохранять", show_alert=True)


@router.callback_query(F.data == "favorites")
async def show_favorites(callback: CallbackQuery):
    favs = await get_favorites(callback.from_user.id)

    if not favs:
        await callback.message.edit_text(
            "⭐ **Избранное пусто**\n\n"
            "Сохраняй полезные ответы кнопкой ⭐",
            parse_mode="Markdown",
            reply_markup=back_menu()
        )
        return

    text = "⭐ **Избранное**\n\n"
    for fav in favs[:5]:
        text += f"📌 {fav[1][:100]}...\n\n"

    await callback.message.edit_text(
        text,
        parse_mode="Markdown",
        reply_markup=back_menu()
    )


# ==================== ИСТОРИЯ ====================

@router.callback_query(F.data == "history")
async def show_history(callback: CallbackQuery):
    hist = await get_history(callback.from_user.id, 5)

    if not hist:
        await callback.message.edit_text(
            "📚 **История пуста**\n\nЗадай первый вопрос!",
            parse_mode="Markdown",
            reply_markup=back_menu()
        )
        return

    mode_names = {
        "solve": "🧮", "write": "✍️", "essay": "📝",
        "check": "🔍", "summary": "📋", "test": "🎯",
        "code": "💻", "translate": "🌐", "explain": "💡",
        "formula": "📐", "plan": "📑", "general": "💬",
        "followup": "🔄"
    }

    text = "📚 **Последние запросы**\n\n"
    for h in hist:
        emoji = mode_names.get(h[0], "📌")
        text += f"{emoji} {h[1][:80]}...\n"
        text += f"🕐 {h[3]}\n\n"

    await callback.message.edit_text(
        text,
        parse_mode="Markdown",
        reply_markup=back_menu()
    )


# ==================== ПРОФИЛЬ ====================

@router.callback_query(F.data == "profile")
async def show_profile(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    total_users = await get_total_users()

    if user:
        tariff_names = {
            "free": "🆓 Бесплатный",
            "standard": "⭐ Стандарт",
            "premium": "💎 Премиум",
            "vip": "👑 VIP"
        }

        limit = DAILY_LIMITS.get(user[4], 5)

        profile_text = (
            f"👤 **Мой профиль**\n\n"
            f"📛 Имя: {user[2]}\n"
            f"🌍 Язык: {user[3]}\n"
            f"📊 Тариф: {tariff_names.get(user[4], 'Бесплатный')}\n"
            f"📅 Запросов сегодня: {user[6]} / {limit}\n"
            f"🎁 Бонусных запросов: {user[10]}\n"
            f"📈 Всего запросов: {user[7]}\n"
            f"👥 Приглашено друзей: {user[9]}\n"
            f"📆 Регистрация: {user[11]}\n\n"
            f"👥 Всего пользователей: {total_users}"
        )

        await callback.message.edit_text(
            profile_text,
            parse_mode="Markdown",
            reply_markup=back_menu()
        )


# ==================== РЕФЕРАЛЬНАЯ ПРОГРАММА ====================

@router.callback_query(F.data == "referral")
async def show_referral(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    bot_info = await callback.bot.get_me()

    ref_link = f"https://t.me/{bot_info.username}?start={callback.from_user.id}"

    text = (
        f"👥 **Реферальная программа**\n\n"
        f"Приглашай друзей и получай **+3 запроса** "
        f"за каждого!\n\n"
        f"👥 Приглашено: {user[9]}\n"
        f"🎁 Бонусных запросов: {user[10]}\n\n"
        f"🔗 Твоя ссылка:\n`{ref_link}`\n\n"
        f"Просто отправь ссылку другу!"
    )

    await callback.message.edit_text(
        text,
        parse_mode="Markdown",
        reply_markup=back_menu()
    )


# ==================== ЯЗЫК ====================

@router.callback_query(F.data == "language")
async def show_language(callback: CallbackQuery):
    await callback.message.edit_text(
        "🌍 **Выбери язык:**",
        parse_mode="Markdown",
        reply_markup=language_menu()
    )


@router.callback_query(F.data.startswith("lang_"))
async def set_lang(callback: CallbackQuery):
    lang = callback.data.replace("lang_", "")

    lang_names = {
        "ru": "🇷🇺 Русский",
        "kz": "🇰🇿 Қазақша",
        "uz": "🇺🇿 O'zbek",
        "kg": "🇰🇬 Кыргыз",
        "ua": "🇺🇦 Українська",
        "en": "🇬🇧 English"
    }

    await set_language(callback.from_user.id, lang)
    await callback.answer(
        f"✅ Язык изменён: {lang_names.get(lang)}",
        show_alert=True
    )
    await callback.message.edit_text(
        "🏠 **Главное меню**\n\nВыбери что нужно 👇",
        parse_mode="Markdown",
        reply_markup=main_menu()
    )


# ==================== ТАРИФЫ ====================

@router.callback_query(F.data == "tariffs")
async def show_tariffs(callback: CallbackQuery):
    tariffs_text = (
        "💎 **Тарифные планы**\n\n"

        "🆓 **Бесплатный**\n"
        "• 5 запросов в день\n"
        "• Базовые функции\n\n"

        "⭐ **Стандарт — 150 Stars**\n"
        "• 50 запросов в день\n"
        "• Все режимы\n"
        "• 30 дней\n\n"

        "💎 **Премиум — 400 Stars**\n"
        "• 500 запросов в день\n"
        "• Все режимы\n"
        "• Длинные работы\n"
        "• 30 дней\n\n"

        "👑 **VIP — 750 Stars**\n"
        "• Безлимит запросов\n"
        "• Все функции\n"
        "• Приоритет\n"
        "• 30 дней"
    )

    await callback.message.edit_text(
        tariffs_text,
        parse_mode="Markdown",
        reply_markup=tariffs_menu()
    )


# ==================== ОПЛАТА STARS ====================

@router.callback_query(F.data.startswith("buy_"))
async def buy_tariff(callback: CallbackQuery):
    tariff = callback.data.replace("buy_", "")

    tariff_info = {
        "standard": ("⭐ Стандарт", 150),
        "premium": ("💎 Премиум", 400),
        "vip": ("👑 VIP", 750)
    }

    name, price = tariff_info.get(tariff, ("", 0))

    await callback.message.answer_invoice(
        title=f"Тариф {name}",
        description=f"Подписка {name} на 30 дней",
        payload=f"tariff_{tariff}",
        currency="XTR",
        prices=[LabeledPrice(label=name, amount=price)]
    )


@router.pre_checkout_query()
async def pre_checkout(query: PreCheckoutQuery):
    await query.answer(ok=True)


@router.message(F.successful_payment)
async def successful_payment(message: Message):
    payload = message.successful_payment.invoice_payload
    tariff = payload.replace("tariff_", "")

    expires = (
        datetime.now() + timedelta(days=30)
    ).strftime("%Y-%m-%d")

    await set_tariff(message.from_user.id, tariff, expires)
    await save_payment(
        message.from_user.id,
        tariff,
        message.successful_payment.total_amount
    )

    tariff_names = {
        "standard": "⭐ Стандарт",
        "premium": "💎 Премиум",
        "vip": "👑 VIP"
    }

    await message.answer(
        f"✅ **Оплата прошла успешно!**\n\n"
        f"Тариф: {tariff_names.get(tariff)}\n"
        f"Действует до: {expires}\n\n"
        f"Приятного использования! 🎉",
        parse_mode="Markdown",
        reply_markup=main_menu()
    )


# ==================== ПОМОЩЬ ====================

@router.callback_query(F.data == "help")
async def show_help(callback: CallbackQuery):
    help_text = (
        "❓ **Помощь**\n\n"
        "**Режимы работы:**\n"
        "🧮 Решение задач — пошаговое решение\n"
        "✍️ Написание работ — рефераты, курсовые\n"
        "📝 Эссе — аргументированное эссе\n"
        "🔍 Антиплагиат — повышение уникальности\n"
        "📋 Конспект — краткое содержание\n"
        "🎯 Тесты — генерация тестов\n"
        "💻 Код — написание кода\n"
        "🌐 Перевод — академический перевод\n"
        "💡 Объяснение — простым языком\n"
        "📐 Формулы — сборник формул\n"
        "📑 План — структура работы\n"
        "💬 Свободный — любой вопрос\n\n"
        "**Команды:**\n"
        "/start — Главное меню\n"
        "/help — Помощь\n\n"
        "**Поддержка:** @твой_username"
    )

    await callback.message.edit_text(
        help_text,
        parse_mode="Markdown",
        reply_markup=back_menu()
    )


# ==================== АДМИН ПАНЕЛЬ ====================

@router.message(Command("admin"))
async def admin_panel(message: Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("⛔ Нет доступа")
        return

    await message.answer(
        "🔧 **Админ панель**",
        parse_mode="Markdown",
        reply_markup=admin_menu()
    )


@router.callback_query(F.data == "admin_stats")
async def admin_stats(callback: CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        return

    stats = await get_stats()

    text = (
        "📊 **Статистика бота**\n\n"
        f"👥 Всего пользователей: {stats['total_users']}\n"
        f"💰 Платных пользователей: {stats['paid_users']}\n"
        f"📨 Всего запросов: {stats['total_requests']}\n"
        f"💳 Всего оплат: {stats['total_payments']}"
    )

    await callback.message.edit_text(
        text,
        parse_mode="Markdown",
        reply_markup=admin_menu()
    )


@router.callback_query(F.data == "admin_broadcast")
async def admin_broadcast(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id != ADMIN_ID:
        return

    await state.set_state(UserState.waiting_for_broadcast)
    await callback.message.edit_text(
        "📨 **Рассылка**\n\nНапиши сообщение для всех пользователей:",
        parse_mode="Markdown",
        reply_markup=back_menu()
    )


@router.message(UserState.waiting_for_broadcast)
async def process_broadcast(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return

    users = await get_all_users()
    sent = 0
    failed = 0

    for user in users:
        try:
            await message.bot.send_message(
                user[0], message.text
            )
            sent += 1
        except Exception:
            failed += 1

    await state.clear()
    await message.answer(
        f"✅ Рассылка завершена\n\n"
        f"📨 Отправлено: {sent}\n"
        f"❌ Ошибок: {failed}",
        reply_markup=admin_menu()
    )


# ==================== ЛЮБОЕ СООБЩЕНИЕ ====================

@router.message()
async def handle_any_message(message: Message):
    await message.answer(
        "👋 Выбери функцию в меню 👇",
        reply_markup=main_menu()
    )