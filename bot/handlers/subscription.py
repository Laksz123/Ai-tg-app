from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, LabeledPrice, PreCheckoutQuery
from aiogram.fsm.context import FSMContext
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.supabase_client_fixed import db
from keyboards import subscription_keyboard, back_keyboard, main_menu_keyboard
from config import SUBSCRIPTION_PRICES

router = Router()

@router.message(F.text == "💳 Подписка")
async def show_subscription(message: Message):
    user = await db.get_or_create_user(message.from_user.id)
    current_sub = user.get("subscription_type", "free").upper()

    subscription_text = f"""
💳 Управление подпиской

Ваша текущая подписка: {current_sub}

📦 Доступные планы:

🆓 FREE (Бесплатно)
• 📝 Текст: 10 запросов/день (GPT-4o Mini, Gemini)
• 🎨 Изображения: 3 запроса/день (FLUX)
• 🎬 Видео: недоступно
• 🎵 Аудио: недоступно

💎 BASIC (990₽/месяц)
• 📝 Текст: 1000 запросов/месяц (все модели)
• 🎨 Изображения: 100 запросов/месяц
• 🎬 Видео: 20 запросов/месяц
• 🎵 Аудио: 50 запросов/месяц

👑 ADVANCED (2990₽/месяц)
• 📝 Текст: 5000 запросов/месяц (все модели)
• 🎨 Изображения: 500 запросов/месяц
• 🎬 Видео: 100 запросов/месяц
• 🎵 Аудио: 200 запросов/месяц
• Приоритетная поддержка

Выберите план для оформления подписки:
"""

    await message.answer(subscription_text, reply_markup=subscription_keyboard())

@router.callback_query(F.data.startswith("sub_"))
async def process_subscription(callback: CallbackQuery, state: FSMContext):
    sub_type = callback.data.replace("sub_", "")

    if sub_type not in SUBSCRIPTION_PRICES:
        await callback.answer("Неверный тип подписки", show_alert=True)
        return

    price_info = SUBSCRIPTION_PRICES[sub_type]
    amount = price_info["amount"]
    currency = price_info["currency"]

    sub_name = {
        "basic": "💎 BASIC",
        "advanced": "👑 ADVANCED"
    }.get(sub_type, sub_type)

    await callback.message.answer(
        f"💳 Оформление подписки {sub_name}\n\n"
        f"💰 Стоимость: {amount} {currency}/месяц\n\n"
        f"⚠️ Интеграция платежной системы в разработке.\n\n"
        f"Для оформления подписки свяжитесь с администратором:\n"
        f"Команда: /admin\n\n"
        f"После оплаты ваша подписка будет активирована автоматически.",
        reply_markup=back_keyboard()
    )

    payment = await db.create_payment(
        user_id=callback.from_user.id,
        amount=amount,
        currency=currency,
        payment_provider="manual",
        payment_id=f"manual_{callback.from_user.id}_{sub_type}",
        subscription_type=sub_type
    )

    await callback.answer()

@router.message(F.text == "💳 Подписка")
async def show_subscription(message: Message):
    user = await db.get_or_create_user(message.from_user.id)
    current_sub = user.get("subscription_type", "free").upper()

    subscription_text = f"""
💳 Управление подпиской

Ваша текущая подписка: {current_sub}

📦 Доступные планы:

🆓 FREE (Бесплатно)
• 📝 Текст: 10 запросов/день (GPT-4o Mini, Gemini)
• 🎨 Изображения: 3 запроса/день (FLUX)
• 🎬 Видео: недоступно
• 🎵 Аудио: недоступно

💎 BASIC (990₽/месяц)
• 📝 Текст: 1000 запросов/месяц (все модели)
• 🎨 Изображения: 100 запросов/месяц
• 🎬 Видео: 20 запросов/месяц
• 🎵 Аудио: 50 запросов/месяц

👑 ADVANCED (2990₽/месяц)
• 📝 Текст: 5000 запросов/месяц (все модели)
• 🎨 Изображения: 500 запросов/месяц
• 🎬 Видео: 100 запросов/месяц
• 🎵 Аудио: 200 запросов/месяц
• Приоритетная поддержка

Выберите план для оформления подписки:
"""

    await message.answer(subscription_text, reply_markup=subscription_keyboard())
