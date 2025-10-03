from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.supabase_client_fixed import db
from keyboards import back_keyboard

router = Router()

@router.message(F.text == "👤 Профиль")
@router.message(F.text == "📊 Статистика")
@router.message(Command("profile"))
async def show_profile(message: Message):
    user = await db.get_or_create_user(message.from_user.id)
    stats = await db.get_user_stats(message.from_user.id)

    subscription = user.get("subscription_type", "free").upper()
    subscription_icon = {
        "FREE": "🆓",
        "BASIC": "💎",
        "ADVANCED": "👑"
    }.get(subscription, "🆓")

    expires_at = user.get("subscription_expires_at")
    expires_text = ""
    if expires_at and subscription != "FREE":
        try:
            expires_date = datetime.fromisoformat(expires_at.replace("Z", "+00:00"))
            expires_text = f"\n📅 Действует до: {expires_date.strftime('%d.%m.%Y %H:%M')}"
        except:
            pass

    profile_text = f"""
👤 Ваш профиль

🆔 ID: {user['id']}
👤 Имя: {user.get('first_name', 'Не указано')}
{f"@{user['username']}" if user.get('username') else ""}

{subscription_icon} Подписка: {subscription}{expires_text}

📊 Статистика:
📝 Всего запросов: {stats['total_requests']}

💳 Лимиты:
"""

    for quota in stats['quotas']:
        model_type_icon = {
            "text": "📝",
            "image": "🎨",
            "video": "🎬",
            "audio": "🎵"
        }.get(quota['model_type'], "🤖")

        model_type_name = {
            "text": "Текст",
            "image": "Изображения",
            "video": "Видео",
            "audio": "Аудио"
        }.get(quota['model_type'], quota['model_type'])

        profile_text += f"{model_type_icon} {model_type_name}: {quota['requests_used']}/{quota['requests_limit']}\n"

    await message.answer(profile_text, reply_markup=back_keyboard())

@router.message(F.text == "📊 Статистика")
async def show_statistics(message: Message):
    history = await db.get_user_history(message.from_user.id, limit=10)

    if not history:
        await message.answer(
            "📊 У вас пока нет истории запросов.\n\n"
            "Начните использовать AI-модели!",
            reply_markup=back_keyboard()
        )
        return

    stats_text = "📊 Последние 10 запросов:\n\n"

    for idx, record in enumerate(history, 1):
        model_icon = {
            "text": "📝",
            "image": "🎨",
            "video": "🎬",
            "audio": "🎵"
        }.get(record['model_type'], "🤖")

        status_icon = "✅" if record['status'] == "completed" else "❌"

        try:
            created = datetime.fromisoformat(record['created_at'].replace("Z", "+00:00"))
            date_str = created.strftime('%d.%m %H:%M')
        except:
            date_str = "N/A"

        prompt_preview = record['prompt'][:50] + "..." if len(record['prompt']) > 50 else record['prompt']

        stats_text += f"{idx}. {model_icon} {record['model_name']} {status_icon}\n"
        stats_text += f"   📅 {date_str}\n"
        stats_text += f"   💬 {prompt_preview}\n\n"

    await message.answer(stats_text, reply_markup=back_keyboard())
