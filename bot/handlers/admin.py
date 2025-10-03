from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.supabase_client import db
from config import ADMIN_USER_IDS
from keyboards import back_keyboard

router = Router()

class AdminStates(StatesGroup):
    waiting_for_user_id = State()
    waiting_for_subscription_type = State()

def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_USER_IDS

@router.message(Command("admin"))
async def admin_panel(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ У вас нет прав администратора.")
        return

    admin_text = """
👨‍💼 Панель администратора

Доступные команды:

/stats - Общая статистика бота
/grant_subscription - Выдать подписку пользователю
/revoke_subscription - Отозвать подписку
/user_info - Информация о пользователе

⚠️ Используйте команды с осторожностью!
"""

    await message.answer(admin_text, reply_markup=back_keyboard())

@router.message(Command("stats"))
async def admin_stats(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ У вас нет прав администратора.")
        return

    try:
        users_count = db.client.table("users").select("id", count="exact").execute()
        requests_count = db.client.table("request_history").select("id", count="exact").execute()
        payments_count = db.client.table("payments").select("id", count="exact").eq("status", "completed").execute()

        free_users = db.client.table("users").select("id", count="exact").eq("subscription_type", "free").execute()
        basic_users = db.client.table("users").select("id", count="exact").eq("subscription_type", "basic").execute()
        advanced_users = db.client.table("users").select("id", count="exact").eq("subscription_type", "advanced").execute()

        stats_text = f"""
📊 Статистика бота

👥 Пользователи:
• Всего: {users_count.count or 0}
• 🆓 FREE: {free_users.count or 0}
• 💎 BASIC: {basic_users.count or 0}
• 👑 ADVANCED: {advanced_users.count or 0}

📝 Запросы:
• Всего выполнено: {requests_count.count or 0}

💳 Платежи:
• Завершенных: {payments_count.count or 0}
"""

        await message.answer(stats_text, reply_markup=back_keyboard())
    except Exception as e:
        await message.answer(f"❌ Ошибка получения статистики: {str(e)}")

@router.message(Command("grant_subscription"))
async def grant_subscription_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        await message.answer("❌ У вас нет прав администратора.")
        return

    await message.answer(
        "👨‍💼 Выдача подписки\n\n"
        "Отправьте Telegram ID пользователя:"
    )
    await state.set_state(AdminStates.waiting_for_user_id)

@router.message(AdminStates.waiting_for_user_id)
async def grant_subscription_get_type(message: Message, state: FSMContext):
    try:
        user_id = int(message.text)
        await state.update_data(target_user_id=user_id)

        await message.answer(
            f"👤 Пользователь ID: {user_id}\n\n"
            "Выберите тип подписки:\n"
            "• basic - Базовая подписка\n"
            "• advanced - Продвинутая подписка\n"
            "• free - Отменить подписку\n\n"
            "Отправьте тип подписки:"
        )
        await state.set_state(AdminStates.waiting_for_subscription_type)
    except ValueError:
        await message.answer("❌ Неверный формат ID. Введите числовой ID пользователя:")

@router.message(AdminStates.waiting_for_subscription_type)
async def grant_subscription_confirm(message: Message, state: FSMContext):
    sub_type = message.text.lower().strip()

    if sub_type not in ["free", "basic", "advanced"]:
        await message.answer("❌ Неверный тип подписки. Используйте: free, basic или advanced")
        return

    data = await state.get_data()
    target_user_id = data.get("target_user_id")

    try:
        user = await db.get_or_create_user(target_user_id)

        if sub_type == "free":
            db.client.table("users").update({
                "subscription_type": "free",
                "subscription_expires_at": None
            }).eq("id", target_user_id).execute()

            await db._update_subscription_quotas(target_user_id, "free")

            await message.answer(
                f"✅ Подписка пользователя {target_user_id} отменена.\n"
                f"Установлен тариф: FREE"
            )
        else:
            expires_at = datetime.utcnow() + timedelta(days=30)

            db.client.table("users").update({
                "subscription_type": sub_type,
                "subscription_expires_at": expires_at.isoformat()
            }).eq("id", target_user_id).execute()

            await db._update_subscription_quotas(target_user_id, sub_type)

            await message.answer(
                f"✅ Подписка выдана!\n\n"
                f"👤 Пользователь: {target_user_id}\n"
                f"💎 Тип: {sub_type.upper()}\n"
                f"📅 До: {expires_at.strftime('%d.%m.%Y %H:%M')}"
            )

    except Exception as e:
        await message.answer(f"❌ Ошибка: {str(e)}")

    await state.clear()

@router.message(Command("user_info"))
async def user_info_request(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ У вас нет прав администратора.")
        return

    parts = message.text.split()
    if len(parts) < 2:
        await message.answer("Использование: /user_info <user_id>")
        return

    try:
        user_id = int(parts[1])
        user = await db.get_or_create_user(user_id)
        stats = await db.get_user_stats(user_id)

        info_text = f"""
👤 Информация о пользователе

🆔 ID: {user['id']}
👤 Имя: {user.get('first_name', 'N/A')}
📱 Username: @{user.get('username', 'N/A')}
💎 Подписка: {user['subscription_type'].upper()}
📅 Регистрация: {user.get('created_at', 'N/A')[:10]}
🕐 Последняя активность: {user.get('last_active_at', 'N/A')[:10]}

📊 Статистика:
• Всего запросов: {stats['total_requests']}

💳 Лимиты:
"""
        for quota in stats['quotas']:
            info_text += f"• {quota['model_type']}: {quota['requests_used']}/{quota['requests_limit']}\n"

        await message.answer(info_text, reply_markup=back_keyboard())

    except ValueError:
        await message.answer("❌ Неверный формат ID")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {str(e)}")
