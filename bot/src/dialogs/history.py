"""Dream history dialog"""
from aiogram.types import CallbackQuery
from aiogram_dialog import Dialog, Window, DialogManager
from aiogram_dialog.widgets.text import Const, Format
from aiogram_dialog.widgets.kbd import Button, Column, Cancel, Select, ScrollingGroup

from src.states.states import HistorySG
from src.database.repositories import DreamRepository
from datetime import datetime


async def get_dreams_list(dialog_manager: DialogManager, **kwargs):
    """Get user's dreams from database"""
    user_id = dialog_manager.event.from_user.id
    session = dialog_manager.middleware_data.get("session")
    
    dreams = []
    if session:
        dream_repo = DreamRepository(session)
        dreams = await dream_repo.get_user_dreams(user_id, limit=20)
    
    # Format dreams for display
    dreams_data = [
        (
            f"🌙 {d.created_at.strftime('%d.%m.%Y')} - {d.dream_text[:50]}...",
            str(d.id)
        )
        for d in dreams
    ]
    
    return {
        "dreams": dreams_data,
        "total": len(dreams),
    }


async def get_dream_detail(dialog_manager: DialogManager, **kwargs):
    """Get selected dream details"""
    dream_id = dialog_manager.dialog_data.get("selected_dream_id")
    session = dialog_manager.middleware_data.get("session")
    
    if not dream_id or not session:
        return {"dream_text": "Сон не найден"}
    
    dream_repo = DreamRepository(session)
    dream = await dream_repo.get_dream(dream_id)
    
    if not dream:
        return {"dream_text": "Сон не найден"}
    
    return {
        "date": dream.created_at.strftime('%d.%m.%Y %H:%M'),
        "dream_text": dream.dream_text,
        "summary": dream.summary or "Нет анализа",
        "interpretation": dream.interpretation or "",
        "recommendations": dream.recommendations or "",
        "rating": "⭐" * dream.rating if dream.rating else "Без оценки",
    }


async def on_select_dream(callback: CallbackQuery, widget: Select, manager: DialogManager, item_id: str):
    """Handle dream selection"""
    manager.dialog_data["selected_dream_id"] = int(item_id)
    await manager.switch_to(HistorySG.view_dream)


async def on_back_to_list(callback: CallbackQuery, button: Button, manager: DialogManager):
    """Back to dreams list"""
    await manager.switch_to(HistorySG.list)


# Dialog definition
history_dialog = Dialog(
    # Window 1: Dreams list
    Window(
        Format("📚 **История снов** (всего: {total})\n\nВыбери сон для просмотра:"),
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
        Format("🌙 **Сон от {date}**\n\n"),
        Format("**Описание:**\n{dream_text}\n\n"),
        Format("**Краткий разбор:**\n{summary}\n\n"),
        Format("**Оценка:** {rating}"),
        Button(Const("◀️ К списку"), id="back_to_list", on_click=on_back_to_list),
        state=HistorySG.view_dream,
        getter=get_dream_detail,
    ),
)
