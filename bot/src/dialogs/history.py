from aiogram.types import CallbackQuery
from aiogram_dialog import Dialog, DialogManager, Window
from aiogram_dialog.widgets.kbd import (
    Button,
    Cancel,
    ScrollingGroup,
    Select,
)
from aiogram_dialog.widgets.text import Const, Format

from src.api_client import APIClient
from src.states.states import HistorySG


async def get_dreams_list(dialog_manager: DialogManager, **kwargs):
    """Get user's dreams from database"""
    user_id = dialog_manager.event.from_user.id

    # Get dreams via API
    api_client = APIClient()
    try:
        dreams_data = await api_client.get_user_dreams(
            telegram_id=user_id, 
            limit=20
        )
        dreams = dreams_data.get("dreams", [])
    except Exception:
        dreams = []

    # Format dreams for display
    formatted_dreams = [
        (
            f"🌙 {d['created_at'][:10]} - {d['dream_text'][:50]}...",
            str(d['id']),
        )
        for d in dreams
    ]

    return {
        "dreams": formatted_dreams,
        "total": len(dreams),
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

    return {
        "date": dream["created_at"][:16].replace("T", " "),
        "dream_text": dream.get("dream_text", ""),
        "summary": dream.get("summary") or "Нет анализа",
        "interpretation": dream.get("interpretation") or "",
        "recommendations": dream.get("recommendations") or "",
        "rating": "⭐" * dream["rating"] if dream.get("rating") else "Без оценки",
    }


async def on_select_dream(
    callback: CallbackQuery,
    widget: Select,
    manager: DialogManager,
    item_id: str,
):
    """Handle dream selection"""
    manager.dialog_data["selected_dream_id"] = int(item_id)
    await manager.switch_to(HistorySG.view_dream)


async def on_back_to_list(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Back to dreams list"""
    await manager.switch_to(HistorySG.list)


# Dialog definition
history_dialog = Dialog(
    # Window 1: Dreams list
    Window(
        Format("📚 <b>ИСТОРИЯ СНОВ</b>\n\n<i>Всего записей: {total}</i>\n"),
        Const("<b>Выбери сон для просмотра:</b>\n"),
        ScrollingGroup(
            Select(
                Format("{item[0]}"),
                id="dreams_select",
                item_id_getter=lambda x: x[1],
                items="dreams",
                on_click=on_select_dream,
            ),
            width=1,
            height=10,
            id="dreams_scroll",
        ),
        Cancel(Const("◀️ Назад в меню")),
        state=HistorySG.list,
        getter=get_dreams_list,
    ),
    # Window 2: Dream details
    Window(
        Format("🌙 <b>СОН ОТ</b> <i>{date}</i>\n"),
        Format("<b>📝 Описание:</b>\n<i>{dream_text}</i>\n\n"),
        Format("<b>📋 Краткий разбор:</b>\n{summary}\n"),
        Button(
            Const("◀️ К списку"), id="back_to_list", on_click=on_back_to_list
        ),
        state=HistorySG.view_dream,
        getter=get_dream_detail,
    ),
)
