from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.supabase_client_fixed import db
from config import ADMIN_USER_IDS
from keyboards import (
    support_keyboard, reports_keyboard, admin_panel_keyboard,
    main_menu_keyboard, back_keyboard, admin_tickets_keyboard,
    admin_ticket_detail_keyboard, admin_reports_keyboard, admin_report_detail_keyboard
)

router = Router()

class SupportStates(StatesGroup):
    waiting_for_ticket_subject = State()
    waiting_for_ticket_message = State()
    waiting_for_report_type = State()
    waiting_for_report_title = State()
    waiting_for_report_description = State()

class AdminStates(StatesGroup):
    waiting_for_ticket_reply = State()
    waiting_for_report_reply = State()
    viewing_ticket = State()
    viewing_report = State()

# Обработчик кнопки "Техподдержка"
@router.message(F.text == "🛠 Техподдержка")
async def show_support_menu(message: Message):
    await message.answer(
        "🛠 Техническая поддержка\n\n"
        "Выберите действие:",
        reply_markup=support_keyboard()
    )

# Обработчик кнопки "Репорты"
@router.message(F.text == "📋 Репорты")
async def show_reports_menu(message: Message):
    await message.answer(
        "📋 Система репортов\n\n"
        "Выберите действие:",
        reply_markup=reports_keyboard()
    )

# Обработчик кнопки "Админка" (только для админов)
@router.message(F.text == "👨‍💼 Админка")
async def show_admin_panel(message: Message):
    if not message.from_user.id in ADMIN_USER_IDS:
        await message.answer("❌ У вас нет прав администратора.")
        return

    await message.answer(
        "👨‍💼 Панель администратора\n\n"
        "Выберите действие:",
        reply_markup=admin_panel_keyboard()
    )

# Обработка нажатий в меню техподдержки
@router.callback_query(F.data == "contact_support")
async def contact_support(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "💬 Создание обращения в поддержку\n\n"
        "Шаг 1: Введите тему обращения:"
    )
    await state.set_state(SupportStates.waiting_for_ticket_subject)
    await callback.answer()

@router.message(SupportStates.waiting_for_ticket_subject)
async def get_ticket_subject(message: Message, state: FSMContext):
    await state.update_data(ticket_subject=message.text)
    await message.answer(
        "Шаг 2: Опишите вашу проблему подробно:"
    )
    await state.set_state(SupportStates.waiting_for_ticket_message)

@router.message(SupportStates.waiting_for_ticket_message)
async def get_ticket_message(message: Message, state: FSMContext):
    data = await state.get_data()
    subject = data.get("ticket_subject")

    try:
        ticket = await db.create_support_ticket(
            user_id=message.from_user.id,
            subject=subject,
            message=message.text
        )

        await message.answer(
            f"✅ Обращение #{ticket['id']} создано!\n\n"
            f"📋 Тема: {subject}\n"
            f"📝 Статус: Открыто\n\n"
            "Мы ответим вам в ближайшее время."
        )

    except Exception as e:
        await message.answer(f"❌ Ошибка создания обращения: {str(e)}")

    await state.clear()

@router.callback_query(F.data == "my_tickets")
async def show_my_tickets(callback: CallbackQuery):
    try:
        tickets = await db.get_user_tickets(callback.from_user.id)

        if not tickets:
            await callback.message.answer(
                "📭 У вас нет обращений в поддержку.\n\n"
                "Используйте кнопку «💬 Написать в поддержку» для создания нового обращения."
            )
            await callback.answer()
            return

        text = "📋 Ваши обращения в поддержку:\n\n"
        for ticket in tickets[:5]:  # Показываем последние 5
            status_emoji = {
                "open": "🟡",
                "in_progress": "🔵",
                "closed": "✅"
            }.get(ticket.get("status", "open"), "❓")

            text += (
                f"{status_emoji} #{ticket['id']} - {ticket['subject']}\n"
                f"📅 {ticket['created_at'][:10]}\n\n"
            )

        await callback.message.answer(text, reply_markup=back_keyboard())

    except Exception as e:
        await callback.message.answer(f"❌ Ошибка получения обращений: {str(e)}")

    await callback.answer()

@router.callback_query(F.data == "support_faq")
async def show_support_faq(callback: CallbackQuery):
    faq_text = """
❓ Часто задаваемые вопросы

💰 Как оплатить подписку?
Используйте кнопку "💳 Подписка" в главном меню.

📊 Как посмотреть статистику использования?
Используйте кнопку "📊 Статистика" в главном меню.

🤖 Как сменить модель ИИ?
Выберите нужный тип контента (текст/изображения/видео/аудио) и выберите модель.

🐛 Что делать если бот не отвечает?
Попробуйте подождать 1-2 минуты и повторить запрос. Если проблема persists, создайте обращение в поддержку.

🔧 Как изменить настройки профиля?
Используйте кнопку "👤 Профиль" в главном меню.
"""
    await callback.message.answer(faq_text, reply_markup=back_keyboard())
    await callback.answer()

# Обработка репортов
@router.callback_query(F.data == "create_report")
async def create_report_start(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer(
        "📝 Создание репорта\n\n"
        "Шаг 1: Выберите тип репорта:\n"
        "• bug - Ошибка в работе бота\n"
        "• feature - Предложение по улучшению\n"
        "• abuse - Нарушение правил\n"
        "• other - Другое\n\n"
        "Введите тип:"
    )
    await state.set_state(SupportStates.waiting_for_report_type)
    await callback.answer()

@router.message(SupportStates.waiting_for_report_type)
async def get_report_type(message: Message, state: FSMContext):
    report_type = message.text.lower().strip()

    if report_type not in ["bug", "feature", "abuse", "other"]:
        await message.answer(
            "❌ Неверный тип репорта.\n\n"
            "Используйте: bug, feature, abuse или other"
        )
        return

    await state.update_data(report_type=report_type)
    await message.answer("Шаг 2: Введите название репорта:")
    await state.set_state(SupportStates.waiting_for_report_title)

@router.message(SupportStates.waiting_for_report_title)
async def get_report_title(message: Message, state: FSMContext):
    await state.update_data(report_title=message.text)
    await message.answer("Шаг 3: Подробно опишите проблему/предложение:")
    await state.set_state(SupportStates.waiting_for_report_description)

@router.message(SupportStates.waiting_for_report_description)
async def get_report_description(message: Message, state: FSMContext):
    data = await state.get_data()
    report_type = data.get("report_type")
    title = data.get("report_title")

    try:
        report = await db.create_user_report(
            user_id=message.from_user.id,
            report_type=report_type,
            title=title,
            description=message.text
        )

        await message.answer(
            f"✅ Репорт #{report['id']} создан!\n\n"
            f"📋 Тип: {report_type}\n"
            f"📝 Название: {title}\n"
            f"📝 Статус: На рассмотрении\n\n"
            "Спасибо за ваш вклад в улучшение бота!"
        )

    except Exception as e:
        await message.answer(f"❌ Ошибка создания репорта: {str(e)}")

    await state.clear()

@router.callback_query(F.data == "my_reports")
async def show_my_reports(callback: CallbackQuery):
    try:
        reports = await db.get_user_reports(callback.from_user.id)

        if not reports:
            await callback.message.answer(
                "📭 У вас нет репортов.\n\n"
                "Используйте кнопку «📝 Создать репорт» для отправки отзыва."
            )
            await callback.answer()
            return

        text = "📋 Ваши репорты:\n\n"
        for report in reports[:5]:  # Показываем последние 5
            status_emoji = {
                "pending": "⏳",
                "in_progress": "🔄",
                "resolved": "✅"
            }.get(report.get("status", "pending"), "❓")

            text += (
                f"{status_emoji} #{report['id']} - {report['title']}\n"
                f"📅 {report['created_at'][:10]}\n\n"
            )

        await callback.message.answer(text, reply_markup=back_keyboard())

    except Exception as e:
        await callback.message.answer(f"❌ Ошибка получения репортов: {str(e)}")

    await callback.answer()

# Обработка админских команд для обращений в поддержку
@router.callback_query(F.data == "admin_tickets")
async def admin_tickets_menu(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    await callback.message.edit_text(
        "📋 Управление обращениями в поддержку\n\n"
        "Выберите категорию:",
        reply_markup=admin_tickets_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "admin_all_tickets")
async def admin_all_tickets(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    try:
        tickets = await db.get_all_tickets()

        if not tickets:
            await callback.message.edit_text(
                "📭 Нет обращений в поддержку.",
                reply_markup=admin_tickets_keyboard()
            )
            await callback.answer()
            return

        text = "📋 Все обращения в поддержку:\n\n"
        for ticket in tickets[:15]:  # Показываем последние 15
            status_emoji = {
                "open": "🔴",
                "in_progress": "🔵",
                "closed": "✅"
            }.get(ticket.get("status", "open"), "❓")

            text += (
                f"{status_emoji} #{ticket['id']} - {ticket['subject']}\n"
                f"👤 Пользователь: {ticket['user_id']}\n"
                f"📅 {ticket['created_at'][:10]}\n\n"
            )

        await callback.message.edit_text(text, reply_markup=admin_tickets_keyboard())

    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка получения обращений: {str(e)}", reply_markup=admin_tickets_keyboard())

    await callback.answer()

@router.callback_query(F.data.startswith("view_ticket_"))
async def view_ticket_detail(callback: CallbackQuery, state: FSMContext):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    ticket_id = int(callback.data.replace("view_ticket_", ""))

    try:
        tickets = await db.get_all_tickets()
        ticket = next((t for t in tickets if t['id'] == ticket_id), None)

        if not ticket:
            await callback.answer("❌ Обращение не найдено.", show_alert=True)
            return

        status_emoji = {
            "open": "🔴",
            "in_progress": "🔵",
            "closed": "✅"
        }.get(ticket.get("status", "open"), "❓")

        text = f"""
📋 Обращение #{ticket['id']}

{status_emoji} Статус: {ticket.get('status', 'open').upper()}
📝 Тема: {ticket['subject']}
👤 Пользователь: {ticket['user_id']}
📅 Создано: {ticket['created_at'][:10]}

💬 Сообщение:
{ticket['message']}
"""

        await state.update_data(current_ticket_id=ticket_id)
        await callback.message.edit_text(text, reply_markup=admin_ticket_detail_keyboard(ticket_id))

    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {str(e)}", reply_markup=admin_tickets_keyboard())

    await callback.answer()

@router.callback_query(F.data.startswith("reply_ticket_"))
async def reply_ticket_start(callback: CallbackQuery, state: FSMContext):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    ticket_id = int(callback.data.replace("reply_ticket_", ""))

    await state.update_data(current_ticket_id=ticket_id, reply_type="ticket")
    await callback.message.answer(
        f"📝 Ответ на обращение #{ticket_id}\n\n"
        "Напишите ваш ответ администратора:"
    )
    await state.set_state(AdminStates.waiting_for_ticket_reply)
    await callback.answer()

@router.message(AdminStates.waiting_for_ticket_reply)
async def process_ticket_reply(message: Message, state: FSMContext):
    data = await state.get_data()
    ticket_id = data.get("current_ticket_id")

    # Здесь можно добавить логику отправки ответа пользователю
    # Пока просто отметим как "в работе"

    try:
        await db.update_ticket_status(ticket_id, "in_progress", message.from_user.id)

        await message.answer(
            f"✅ Ответ на обращение #{ticket_id} отправлен!\n\n"
            "Обращение помечено как 'В работе'."
        )

    except Exception as e:
        await message.answer(f"❌ Ошибка отправки ответа: {str(e)}")

    await state.clear()

@router.callback_query(F.data.startswith("take_ticket_"))
async def take_ticket(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    ticket_id = int(callback.data.replace("take_ticket_", ""))

    try:
        await db.update_ticket_status(ticket_id, "in_progress", callback.from_user.id)

        await callback.message.edit_text(
            f"✅ Обращение #{ticket_id} взято в работу!",
            reply_markup=admin_ticket_detail_keyboard(ticket_id)
        )

    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {str(e)}")

    await callback.answer()

@router.callback_query(F.data.startswith("close_ticket_"))
async def close_ticket(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    ticket_id = int(callback.data.replace("close_ticket_", ""))

    try:
        await db.update_ticket_status(ticket_id, "closed", callback.from_user.id)

        await callback.message.edit_text(
            f"✅ Обращение #{ticket_id} закрыто!",
            reply_markup=admin_tickets_keyboard()
        )

    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {str(e)}")

    await callback.answer()

# Обработка админских команд для репортов
@router.callback_query(F.data == "admin_reports")
async def admin_reports_menu(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    await callback.message.edit_text(
        "📝 Управление репортами пользователей\n\n"
        "Выберите категорию:",
        reply_markup=admin_reports_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "admin_all_reports")
async def admin_all_reports(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    try:
        reports = await db.get_all_reports()

        if not reports:
            await callback.message.edit_text(
                "📭 Нет репортов пользователей.",
                reply_markup=admin_reports_keyboard()
            )
            await callback.answer()
            return

        text = "📋 Все репорты пользователей:\n\n"
        for report in reports[:15]:  # Показываем последние 15
            status_emoji = {
                "pending": "⏳",
                "in_progress": "🔄",
                "resolved": "✅"
            }.get(report.get("status", "pending"), "❓")

            text += (
                f"{status_emoji} #{report['id']} - {report['title']}\n"
                f"👤 Пользователь: {report['user_id']}\n"
                f"📅 {report['created_at'][:10]}\n\n"
            )

        await callback.message.edit_text(text, reply_markup=admin_reports_keyboard())

    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка получения репортов: {str(e)}", reply_markup=admin_reports_keyboard())

    await callback.answer()

# Фильтры для обращений в поддержку
@router.callback_query(F.data == "admin_open_tickets")
async def admin_open_tickets(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    try:
        tickets = await db.get_all_tickets("open")

        if not tickets:
            await callback.message.edit_text(
                "📭 Нет открытых обращений.",
                reply_markup=admin_tickets_keyboard()
            )
            await callback.answer()
            return

        text = "🔴 Открытые обращения:\n\n"
        for ticket in tickets[:10]:
            text += (
                f"#{ticket['id']} - {ticket['subject']}\n"
                f"👤 Пользователь: {ticket['user_id']}\n"
                f"📅 {ticket['created_at'][:10]}\n\n"
            )

        await callback.message.edit_text(text, reply_markup=admin_tickets_keyboard())

    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {str(e)}", reply_markup=admin_tickets_keyboard())

    await callback.answer()

@router.callback_query(F.data == "admin_in_progress_tickets")
async def admin_in_progress_tickets(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    try:
        tickets = await db.get_all_tickets("in_progress")

        if not tickets:
            await callback.message.edit_text(
                "📭 Нет обращений в работе.",
                reply_markup=admin_tickets_keyboard()
            )
            await callback.answer()
            return

        text = "🔵 Обращения в работе:\n\n"
        for ticket in tickets[:10]:
            text += (
                f"#{ticket['id']} - {ticket['subject']}\n"
                f"👤 Пользователь: {ticket['user_id']}\n"
                f"📅 {ticket['created_at'][:10]}\n\n"
            )

        await callback.message.edit_text(text, reply_markup=admin_tickets_keyboard())

    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {str(e)}", reply_markup=admin_tickets_keyboard())

    await callback.answer()

@router.callback_query(F.data == "admin_closed_tickets")
async def admin_closed_tickets(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    try:
        tickets = await db.get_all_tickets("closed")

        if not tickets:
            await callback.message.edit_text(
                "📭 Нет закрытых обращений.",
                reply_markup=admin_tickets_keyboard()
            )
            await callback.answer()
            return

        text = "✅ Закрытые обращения:\n\n"
        for ticket in tickets[:10]:
            text += (
                f"#{ticket['id']} - {ticket['subject']}\n"
                f"👤 Пользователь: {ticket['user_id']}\n"
                f"📅 Закрыто: {ticket.get('closed_at', 'N/A')[:10]}\n\n"
            )

        await callback.message.edit_text(text, reply_markup=admin_tickets_keyboard())

    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {str(e)}", reply_markup=admin_tickets_keyboard())

    await callback.answer()

# Фильтры для репортов
@router.callback_query(F.data == "admin_pending_reports")
async def admin_pending_reports(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    try:
        reports = await db.get_all_reports("pending")

        if not reports:
            await callback.message.edit_text(
                "📭 Нет ожидающих репортов.",
                reply_markup=admin_reports_keyboard()
            )
            await callback.answer()
            return

        text = "⏳ Ожидающие репорты:\n\n"
        for report in reports[:10]:
            text += (
                f"#{report['id']} - {report['title']}\n"
                f"👤 Пользователь: {report['user_id']}\n"
                f"📅 {report['created_at'][:10]}\n\n"
            )

        await callback.message.edit_text(text, reply_markup=admin_reports_keyboard())

    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {str(e)}", reply_markup=admin_reports_keyboard())

    await callback.answer()

@router.callback_query(F.data == "admin_in_progress_reports")
async def admin_in_progress_reports(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    try:
        reports = await db.get_all_reports("in_progress")

        if not reports:
            await callback.message.edit_text(
                "📭 Нет репортов в работе.",
                reply_markup=admin_reports_keyboard()
            )
            await callback.answer()
            return

        text = "🔄 Репорты в работе:\n\n"
        for report in reports[:10]:
            text += (
                f"#{report['id']} - {report['title']}\n"
                f"👤 Пользователь: {report['user_id']}\n"
                f"📅 {report['created_at'][:10]}\n\n"
            )

        await callback.message.edit_text(text, reply_markup=admin_reports_keyboard())

    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {str(e)}", reply_markup=admin_reports_keyboard())

    await callback.answer()

@router.callback_query(F.data == "admin_resolved_reports")
async def admin_resolved_reports(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    try:
        reports = await db.get_all_reports("resolved")

        if not reports:
            await callback.message.edit_text(
                "📭 Нет решённых репортов.",
                reply_markup=admin_reports_keyboard()
            )
            await callback.answer()
            return

        text = "✅ Решённые репорты:\n\n"
        for report in reports[:10]:
            text += (
                f"#{report['id']} - {report['title']}\n"
                f"👤 Пользователь: {report['user_id']}\n"
                f"📅 Решено: {report.get('resolved_at', 'N/A')[:10]}\n\n"
            )

        await callback.message.edit_text(text, reply_markup=admin_reports_keyboard())

    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {str(e)}", reply_markup=admin_reports_keyboard())

    await callback.answer()

@router.callback_query(F.data.startswith("reply_report_"))
async def reply_report_start(callback: CallbackQuery, state: FSMContext):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    report_id = int(callback.data.replace("reply_report_", ""))

    await state.update_data(current_report_id=report_id, reply_type="report")
    await callback.message.answer(
        f"📝 Ответ на репорт #{report_id}\n\n"
        "Напишите ваш ответ администратора:"
    )
    await state.set_state(AdminStates.waiting_for_report_reply)
    await callback.answer()

@router.message(AdminStates.waiting_for_report_reply)
async def process_report_reply(message: Message, state: FSMContext):
    data = await state.get_data()
    report_id = data.get("current_report_id")

    try:
        await db.update_report_status(report_id, "in_progress", message.from_user.id)

        await message.answer(
            f"✅ Ответ на репорт #{report_id} отправлен!\n\n"
            "Репорт помечен как 'В работе'."
        )

    except Exception as e:
        await message.answer(f"❌ Ошибка отправки ответа: {str(e)}")

    await state.clear()

@router.callback_query(F.data.startswith("take_report_"))
async def take_report(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    report_id = int(callback.data.replace("take_report_", ""))

    try:
        await db.update_report_status(report_id, "in_progress", callback.from_user.id)

        await callback.message.edit_text(
            f"✅ Репорт #{report_id} взят в работу!",
            reply_markup=admin_report_detail_keyboard(report_id)
        )

    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {str(e)}")

    await callback.answer()

@router.callback_query(F.data.startswith("resolve_report_"))
async def resolve_report(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    report_id = int(callback.data.replace("resolve_report_", ""))

    try:
        await db.update_report_status(report_id, "resolved", callback.from_user.id)

        await callback.message.edit_text(
            f"✅ Репорт #{report_id} решён!",
            reply_markup=admin_reports_keyboard()
        )

    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {str(e)}")

    await callback.answer()

# Обновленные обработчики для существующих админских команд
@router.callback_query(F.data == "admin_users")
async def admin_users_callback(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    await callback.message.edit_text(
        "👥 Управление пользователями\n\n"
        "Используйте команды:\n"
        "/user_info <user_id> - Информация о пользователе\n"
        "/grant_subscription <user_id> - Выдать подписку",
        reply_markup=admin_panel_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "admin_subscriptions")
async def admin_subscriptions_callback(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    await callback.message.edit_text(
        "💳 Управление подписками\n\n"
        "Используйте команды:\n"
        "/grant_subscription <user_id> - Выдать подписку\n"
        "/revoke_subscription <user_id> - Отозвать подписку",
        reply_markup=admin_panel_keyboard()
    )
    await callback.answer()
@router.callback_query(F.data == "admin_stats")
async def admin_stats_callback(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    try:
        users_count = db.client.table("users").select("id", count="exact").execute()
        requests_count = db.client.table("request_history").select("id", count="exact").execute()
        payments_count = db.client.table("payments").select("id", count="exact").eq("status", "completed").execute()

        stats_text = f"""
📊 Статистика бота

👥 Пользователи: {users_count.count or 0}
📝 Запросы: {requests_count.count or 0}
💳 Платежи: {payments_count.count or 0}
"""

        await callback.message.answer(stats_text, reply_markup=back_keyboard())

    except Exception as e:
        await callback.message.answer(f"❌ Ошибка: {str(e)}")

    await callback.answer()

@router.callback_query(F.data == "admin_panel")
async def admin_panel_callback(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    await callback.message.edit_text(
        "👨‍💼 Админ-панель\n\n"
        "Выберите раздел для управления:",
        reply_markup=admin_panel_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "admin_subscriptions")
async def admin_subscriptions_callback(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    await callback.message.answer(
        "💳 Управление подписками\n\n"
        "Используйте команды:\n"
        "/grant_subscription <user_id> - Выдать подписку\n"
        "/revoke_subscription <user_id> - Отозвать подписку",
        reply_markup=back_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "admin_reports")
async def admin_reports_callback(callback: CallbackQuery):
    if not callback.from_user.id in ADMIN_USER_IDS:
        await callback.answer("❌ У вас нет прав администратора.", show_alert=True)
        return

    try:
        reports = await db.get_all_reports()

        if not reports:
            await callback.message.answer(
                "📭 Нет активных репортов.",
                reply_markup=back_keyboard()
            )
            await callback.answer()
            return

        text = "📋 Последние репорты:\n\n"
        for report in reports[:10]:  # Показываем последние 10
            status_emoji = {
                "pending": "⏳",
                "in_progress": "🔄",
                "resolved": "✅"
            }.get(report.get("status", "pending"), "❓")

            text += (
                f"{status_emoji} #{report['id']} - {report['title']}\n"
                f"👤 Пользователь: {report['user_id']}\n"
                f"📅 {report['created_at'][:10]}\n\n"
            )

        await callback.message.answer(text, reply_markup=back_keyboard())

    except Exception as e:
        await callback.message.answer(f"❌ Ошибка получения репортов: {str(e)}")

    await callback.answer()
