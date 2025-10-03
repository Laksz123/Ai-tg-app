from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.supabase_client import db
from ai_models.model_registry import model_registry
from keyboards import (
    text_models_keyboard, image_models_keyboard,
    video_models_keyboard, audio_models_keyboard,
    main_menu_keyboard
)

router = Router()

class GenerationStates(StatesGroup):
    waiting_for_prompt = State()

@router.message(F.text == "📝 Текстовые модели")
async def show_text_models(message: Message):
    await message.answer(
        "🤖 Выберите текстовую модель:\n\n"
        "Нажмите на модель, чтобы увидеть описание и начать работу.",
        reply_markup=text_models_keyboard()
    )

@router.message(F.text == "🎨 Изображения")
async def show_image_models(message: Message):
    await message.answer(
        "🎨 Выберите модель для генерации изображений:\n\n"
        "Нажмите на модель, чтобы увидеть описание и начать работу.",
        reply_markup=image_models_keyboard()
    )

@router.message(F.text == "🎬 Видео")
async def show_video_models(message: Message):
    await message.answer(
        "🎬 Выберите модель для генерации видео:\n\n"
        "Нажмите на модель, чтобы увидеть описание и начать работу.",
        reply_markup=video_models_keyboard()
    )

@router.message(F.text == "🎵 Аудио")
async def show_audio_models(message: Message):
    await message.answer(
        "🎵 Выберите модель для генерации музыки:\n\n"
        "Нажмите на модель, чтобы увидеть описание и начать работу.",
        reply_markup=audio_models_keyboard()
    )

@router.callback_query(F.data.startswith("model_"))
async def model_selected(callback: CallbackQuery, state: FSMContext):
    model_id = callback.data.replace("model_", "")
    model = model_registry.get_model(model_id)

    if not model:
        await callback.answer("Модель недоступна", show_alert=True)
        return

    can_use = await db.check_and_use_quota(callback.from_user.id, model.model_type)

    if not can_use:
        quota = await db.get_user_quota(callback.from_user.id, model.model_type)
        await callback.answer(
            f"❌ Лимит запросов исчерпан!\n\n"
            f"Использовано: {quota['requests_used']}/{quota['requests_limit']}\n"
            f"Обновление: {quota['reset_at']}\n\n"
            f"Оформите подписку для увеличения лимитов.",
            show_alert=True
        )
        return

    await state.update_data(model_id=model_id, model_type=model.model_type)
    await state.set_state(GenerationStates.waiting_for_prompt)

    description = model.get_description()
    model_icon = {
        "text": "📝",
        "image": "🎨",
        "video": "🎬",
        "audio": "🎵"
    }.get(model.model_type, "🤖")

    await callback.message.answer(
        f"{model_icon} Модель: {model.model_name}\n\n"
        f"📖 {description}\n\n"
        f"✍️ Отправьте ваш запрос:",
        reply_markup=main_menu_keyboard()
    )
    await callback.answer()

@router.message(GenerationStates.waiting_for_prompt)
async def process_generation(message: Message, state: FSMContext):
    data = await state.get_data()
    model_id = data.get("model_id")
    model_type = data.get("model_type")

    if not model_id:
        await message.answer("Ошибка: модель не выбрана")
        await state.clear()
        return

    model = model_registry.get_model(model_id)
    if not model:
        await message.answer("Ошибка: модель недоступна")
        await state.clear()
        return

    processing_msg = await message.answer("⏳ Обрабатываю ваш запрос...")

    try:
        result = await model.generate(message.text)

        if result.get("success"):
            if model_type == "text":
                response_text = result.get("response", "Нет ответа")
                tokens = result.get("tokens_used", 0)

                await processing_msg.edit_text(
                    f"✅ Ответ от {model.model_name}:\n\n{response_text}\n\n"
                    f"📊 Токенов использовано: {tokens}"
                )

                await db.log_request(
                    user_id=message.from_user.id,
                    model_name=model.model_name,
                    model_type=model_type,
                    prompt=message.text,
                    response=response_text,
                    tokens_used=tokens,
                    status="completed"
                )

            elif model_type in ["image", "video", "audio"]:
                file_url = result.get("file_url")

                if file_url:
                    await processing_msg.delete()
                    if model_type == "image":
                        await message.answer_photo(
                            file_url,
                            caption=f"✅ Изображение создано моделью {model.model_name}"
                        )
                    else:
                        await message.answer(
                            f"✅ Файл создан моделью {model.model_name}:\n{file_url}"
                        )

                    await db.log_request(
                        user_id=message.from_user.id,
                        model_name=model.model_name,
                        model_type=model_type,
                        prompt=message.text,
                        file_url=file_url,
                        status="completed"
                    )
                else:
                    await processing_msg.edit_text("❌ Не удалось получить файл")
        else:
            error = result.get("error", "Неизвестная ошибка")
            await processing_msg.edit_text(f"❌ Ошибка: {error}")

            await db.log_request(
                user_id=message.from_user.id,
                model_name=model.model_name,
                model_type=model_type,
                prompt=message.text,
                status="failed",
                error_message=error
            )

    except Exception as e:
        await processing_msg.edit_text(f"❌ Произошла ошибка: {str(e)}")

        await db.log_request(
            user_id=message.from_user.id,
            model_name=model.model_name,
            model_type=model_type,
            prompt=message.text,
            status="failed",
            error_message=str(e)
        )

    await state.clear()
