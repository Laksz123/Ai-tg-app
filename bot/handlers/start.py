from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.supabase_client_fixed import db
from keyboards import main_menu_keyboard, back_keyboard, support_keyboard, reports_keyboard, admin_panel_keyboard

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    user = await db.get_or_create_user(
        user_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name
    )

    welcome_text = f"""
    👋 Добро пожаловать, {message.from_user.first_name}!

    Я AI Assistant Bot - ваш универсальный помощник для работы с передовыми AI-моделями.

    • 📝 Генерация текста (GPT, Claude, Gemini, DeepSeek)
    • 🎨 Создание изображений (FLUX, DALL-E, Midjourney)
    • 🎬 Генерация видео (Veo, Kling, Hailuo, Pika)
    • 🎵 Создание музыки (Suno)

    📊 Ваш статус: {user['subscription_type'].upper()}

    Выберите категорию в меню ниже:
    """

    await message.answer(welcome_text, reply_markup=main_menu_keyboard())

@router.message(Command("help"))
async def cmd_help(message: Message):
    help_text = """
ℹ️ Справка по использованию бота

📝 Текстовые модели:
Выберите модель и отправьте свой запрос. Бот вернет сгенерированный текст.

🎨 Изображения:
Выберите модель и опишите, какое изображение хотите получить.

🎬 Видео:
Опишите сцену, которую хотите создать в видео.

🎵 Аудио:
Опишите стиль и содержание музыки.

💎 Подписки:
• FREE: Ограниченный доступ к базовым моделям
• BASIC (990₽/мес): Расширенный доступ ко всем моделям
• ADVANCED (2990₽/мес): Максимальные лимиты

📊 Команды:
/start - Начать работу
/help - Справка
/profile - Профиль и статистика
/cancel - Отменить текущее действие
"""

    await message.answer(help_text, reply_markup=back_keyboard())
