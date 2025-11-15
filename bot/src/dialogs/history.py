from aiogram.types import CallbackQuery
from aiogram_dialog import Dialog, DialogManager, Window
from aiogram_dialog.widgets.kbd import (
    Button,
    Cancel,
    Row,
    Select,
    StubScroll,
    SwitchTo,
)
from aiogram_dialog.widgets.text import Const, Format

from src.api_client import APIClient
from src.states.states import HistorySG


async def get_dreams_list(dialog_manager: DialogManager, **kwargs):
    """Get user's dreams from API"""
    user_id = dialog_manager.event.from_user.id

    # Get dreams via API
    api_client = APIClient()
    try:
        dreams_data = await api_client.get_user_dreams(
            telegram_id=user_id, 
            limit=100  # Получаем больше для пагинации
        )
        all_dreams = dreams_data.get("dreams", [])
    except Exception:
        all_dreams = []

    # Pagination settings
    page_size = 5
    current_page = await dialog_manager.find("dreams_scroll").get_page()
    
    # Calculate pagination
    total_dreams = len(all_dreams)
    total_pages = (total_dreams + page_size - 1) // page_size if total_dreams > 0 else 1
    start_idx = current_page * page_size
    end_idx = start_idx + page_size
    
    # Get dreams for current page
    page_dreams = all_dreams[start_idx:end_idx]
    
    # Format dreams for display
    formatted_dreams = [
        (
            f"🌙 {d['created_at'][:10]} - {d['dream_text'][:50]}...",
            str(d['id']),
        )
        for d in page_dreams
    ]

    return {
        "dreams": formatted_dreams,
        "total": total_dreams,
        "has_dreams": total_dreams > 0,
        "current_page": current_page + 1,
        "total_pages": total_pages,
    }


async def get_dream_detail(dialog_manager: DialogManager, **kwargs):
    """Get selected dream details"""
    dream_id = dialog_manager.dialog_data.get("selected_dream_id")

    if not dream_id:
        return {"dream_text": "Сон не найден"}

    # Get dream via API
    api_client = APIClient()
    try:
        dream = await api_client.get_dream(dream_id)
    except Exception:
        return {"dream_text": "Сон не найден"}

    if not dream:
        return {"dream_text": "Сон не найден"}

    # Format emotions
    emotions_list = dream.get("emotions", [])
    if emotions_list and isinstance(emotions_list, list):
        emotions = ", ".join(emotions_list)
    else:
        emotions = "Не указаны"
    
    # Format life themes
    themes_list = dream.get("life_themes", [])
    if themes_list and isinstance(themes_list, list):
        themes = ", ".join(themes_list)
    else:
        themes = "Не указаны"
    
    # Format recurring
    if dream.get("is_recurring") is True:
        recurring = "Да ✓"
    elif dream.get("is_recurring") is False:
        recurring = "Нет"
    else:
        recurring = "Не указано"
    
    # Format mode
    mode = dream.get("mode", "short")
    mode_text = "🔍 Развёрнутый анализ" if mode == "detailed" else "⚡ Краткий анализ"

    return {
        "date": dream["created_at"][:16].replace("T", " "),
        "dream_text": dream.get("dream_text", ""),
        "emotions": emotions,
        "themes": themes,
        "recurring": recurring,
        "mode": mode_text,
        "interpretation": dream.get("interpretation") or "Нет интерпретации",
        "recommendations": dream.get("recommendations") or "Нет рекомендаций",
    }


async def on_select_dream(
    callback: CallbackQuery,
    widget: Select,
    manager: DialogManager,
    item_id: str,
):
    """Handle dream selection"""
    manager.dialog_data["selected_dream_id"] = int(item_id)
    await manager.switch_to(HistorySG.view_info)


async def on_delete_dream(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Delete selected dream"""
    dream_id = manager.dialog_data.get("selected_dream_id")
    
    if not dream_id:
        await callback.answer("❌ Сон не найден")
        return
    
    api_client = APIClient()
    try:
        await api_client.delete_dream(dream_id=dream_id)
        await callback.answer("✅ Сон удалён")
        # Clear selected dream
        manager.dialog_data.pop("selected_dream_id", None)
        # Return to list
        await manager.switch_to(HistorySG.list)
    except Exception as e:
        await callback.answer(f"❌ Ошибка: {str(e)[:50]}")


# Dialog definition
history_dialog = Dialog(
    # Window 1: Dreams list
    Window(
        Format("📚 <b>ИСТОРИЯ СНОВ</b>\n"),
        Format("Выбери сон, чтобы посмотреть его разбор:\n", when="has_dreams"),
        Format("<i>У тебя пока нет сохранённых снов.\nРасскажи мне о своём первом сне!</i>\n", when=lambda data, widget, manager: not data.get("has_dreams")),
        Format("<i>Всего записей: {total} | Страница {current_page}/{total_pages}</i>\n\n", when="has_dreams"),
        Select(
            Format("{item[0]}"),
            id="dreams_select",
            item_id_getter=lambda x: x[1],
            items="dreams",
            on_click=on_select_dream,
            when="has_dreams",
        ),
        Row(
            StubScroll(id="dreams_scroll", pages="dreams"),
            when="has_dreams",
        ),
        Cancel(Const("◀️ Главное меню")),
        state=HistorySG.list,
        getter=get_dreams_list,
    ),
    
    # Window 2: Dream info
    Window(
        Format("🌙 <b>СОН ОТ {date}</b>\n\n"),
        Format("📝 <b>Описание сна:</b>\n<i>{dream_text}</i>\n\n"),
        Format("🎭<b>Эмоции:</b> {emotions}\n"),
        Format("📖 <b>Жизненные темы:</b> {themes}\n"),
        Format("🔄 <b>Повторяющийся:</b> {recurring}\n"),
        Format("⚙️ <b>Режим анализа:</b> {mode}\n"),
        Row(
            SwitchTo(
                Const("🧠 Интерпретация"),
                id="to_interpretation",
                state=HistorySG.view_interpretation,
            ),
            SwitchTo(
                Const("💡 Рекомендации"),
                id="to_recommendations",
                state=HistorySG.view_recommendations,
            ),
        ),
        SwitchTo(
            Const("🗑️ Удалить сон"),
            id="to_delete_confirm",
            state=HistorySG.delete_confirm,
        ),
        SwitchTo(
            Const("◀️ К списку"),
            id="back_to_list",
            state=HistorySG.list,
        ),
        state=HistorySG.view_info,
        getter=get_dream_detail,
    ),
    
    # Window 3: Interpretation
    Window(
        Format("🧠 <b>ПСИХОЛОГИЧЕСКАЯ ИНТЕРПРЕТАЦИЯ</b>\n\n"),
        Format("{interpretation}\n"),
        Row(
            SwitchTo(
                Const("📋 Информация"),
                id="to_info",
                state=HistorySG.view_info,
            ),
            SwitchTo(
                Const("💡 Рекомендации"),
                id="to_recommendations",
                state=HistorySG.view_recommendations,
            ),
        ),
        SwitchTo(
            Const("◀️ К списку"),
            id="back_to_list",
            state=HistorySG.list,
        ),
        state=HistorySG.view_interpretation,
        getter=get_dream_detail,
    ),
    
    # Window 4: Recommendations
    Window(
        Format("💡 <b>РЕКОМЕНДАЦИИ</b>\n\n"),
        Format("{recommendations}\n"),
        Row(
            SwitchTo(
                Const("📋 Информация"),
                id="to_info",
                state=HistorySG.view_info,
            ),
            SwitchTo(
                Const("🧠 Интерпретация"),
                id="to_interpretation",
                state=HistorySG.view_interpretation,
            ),
        ),
        SwitchTo(
            Const("◀️ К списку"),
            id="back_to_list",
            state=HistorySG.list,
        ),
        state=HistorySG.view_recommendations,
        getter=get_dream_detail,
    ),
    
    # Window 5: Delete confirmation
    Window(
        Const("⚠️ <b>УДАЛЕНИЕ СНА</b>\n\n"),
        Const("Вы уверены, что хотите удалить этот сон?\n\n"),
        Const("<i>Это действие нельзя отменить.</i>"),
        Row(
            Button(
                Const("✅ Да, удалить"),
                id="confirm_delete",
                on_click=on_delete_dream,
            ),
            SwitchTo(
                Const("❌ Отмена"),
                id="cancel_delete",
                state=HistorySG.view_info,
            ),
        ),
        state=HistorySG.delete_confirm,
    ),
)
