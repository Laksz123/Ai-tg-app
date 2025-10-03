from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton

def main_menu_keyboard() -> ReplyKeyboardMarkup:
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📝 Текстовые модели"), KeyboardButton(text="🎨 Изображения")],
            [KeyboardButton(text="🎬 Видео"), KeyboardButton(text="🎵 Аудио")],
            [KeyboardButton(text="👤 Профиль"), KeyboardButton(text="💳 Подписка")],
            [KeyboardButton(text="📊 Статистика"), KeyboardButton(text="ℹ️ Помощь")],
            [KeyboardButton(text="🛠 Техподдержка"), KeyboardButton(text="📋 Репорты")]
        ],
        resize_keyboard=True
    )
    return keyboard

def text_models_keyboard() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="GPT-4o", callback_data="model_gpt-4o")],
        [InlineKeyboardButton(text="GPT-4o Mini", callback_data="model_gpt-4o-mini")],
        [InlineKeyboardButton(text="Claude 3.5 Sonnet", callback_data="model_claude-3.5-sonnet")],
        [InlineKeyboardButton(text="Claude 3.5 Haiku", callback_data="model_claude-3.5-haiku")],
        [InlineKeyboardButton(text="Gemini 2.0 Flash", callback_data="model_gemini-2.0-flash")],
        [InlineKeyboardButton(text="DeepSeek Chat", callback_data="model_deepseek-chat")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_main")]
    ])
    return keyboard

def image_models_keyboard() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="FLUX Pro", callback_data="model_flux-pro")],
        [InlineKeyboardButton(text="Stable Diffusion (эконом)", callback_data="model_stable-diffusion")],
        [InlineKeyboardButton(text="DALL-E 3", callback_data="model_dall-e-3")],
        [InlineKeyboardButton(text="Midjourney", callback_data="model_midjourney")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_main")]
    ])
    return keyboard

def video_models_keyboard() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Veo 3", callback_data="model_veo-3")],
        [InlineKeyboardButton(text="Kling 1.5", callback_data="model_kling-1.5")],
        [InlineKeyboardButton(text="Hailuo 02", callback_data="model_hailuo-02")],
        [InlineKeyboardButton(text="Pika 1.5", callback_data="model_pika-1.5")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_main")]
    ])
    return keyboard

def audio_models_keyboard() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Suno v3.5", callback_data="model_suno-v3.5")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_main")]
    ])
    return keyboard

def subscription_keyboard() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💎 Basic (990₽/мес)", callback_data="sub_basic")],
        [InlineKeyboardButton(text="👑 Advanced (2990₽/мес)", callback_data="sub_advanced")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_main")]
    ])
    return keyboard

def confirm_payment_keyboard(payment_url: str) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 Оплатить", url=payment_url)],
        [InlineKeyboardButton(text="✅ Проверить оплату", callback_data="check_payment")],
        [InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_payment")]
    ])
    return keyboard

def admin_panel_keyboard() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Статистика бота", callback_data="admin_stats")],
        [InlineKeyboardButton(text="📋 Обращения в поддержку", callback_data="admin_tickets")],
        [InlineKeyboardButton(text="📝 Репорты пользователей", callback_data="admin_reports")],
        [InlineKeyboardButton(text="👥 Управление пользователями", callback_data="admin_users")],
        [InlineKeyboardButton(text="💳 Управление подписками", callback_data="admin_subscriptions")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_main")]
    ])
    return keyboard

def support_keyboard() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💬 Написать в поддержку", callback_data="contact_support")],
        [InlineKeyboardButton(text="📋 Мои обращения", callback_data="my_tickets")],
        [InlineKeyboardButton(text="❓ Часто задаваемые вопросы", callback_data="support_faq")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_main")]
    ])
    return keyboard

def reports_keyboard() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📝 Создать репорт", callback_data="create_report")],
        [InlineKeyboardButton(text="📋 Мои репорты", callback_data="my_reports")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_main")]
    ])
    return keyboard

def admin_tickets_keyboard() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📬 Все обращения", callback_data="admin_all_tickets")],
        [InlineKeyboardButton(text="🔴 Открытые", callback_data="admin_open_tickets")],
        [InlineKeyboardButton(text="🔵 В работе", callback_data="admin_in_progress_tickets")],
        [InlineKeyboardButton(text="✅ Закрытые", callback_data="admin_closed_tickets")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="admin_panel")]
    ])
    return keyboard

def admin_ticket_detail_keyboard(ticket_id: int) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Ответить", callback_data=f"reply_ticket_{ticket_id}")],
        [InlineKeyboardButton(text="🔄 Взять в работу", callback_data=f"take_ticket_{ticket_id}")],
        [InlineKeyboardButton(text="✅ Закрыть", callback_data=f"close_ticket_{ticket_id}")],
        [InlineKeyboardButton(text="◀️ К списку обращений", callback_data="admin_all_tickets")]
    ])
    return keyboard

def admin_reports_keyboard() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📝 Все репорты", callback_data="admin_all_reports")],
        [InlineKeyboardButton(text="⏳ Ожидают", callback_data="admin_pending_reports")],
        [InlineKeyboardButton(text="🔄 В работе", callback_data="admin_in_progress_reports")],
        [InlineKeyboardButton(text="✅ Решённые", callback_data="admin_resolved_reports")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="admin_panel")]
    ])
    return keyboard

def admin_report_detail_keyboard(report_id: int) -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Ответить", callback_data=f"reply_report_{report_id}")],
        [InlineKeyboardButton(text="🔄 Взять в работу", callback_data=f"take_report_{report_id}")],
        [InlineKeyboardButton(text="✅ Решить", callback_data=f"resolve_report_{report_id}")],
        [InlineKeyboardButton(text="◀️ К списку репортов", callback_data="admin_all_reports")]
    ])
    return keyboard

def back_keyboard() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_main")]
    ])
    return keyboard
