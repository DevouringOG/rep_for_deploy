from aiogram.types import CallbackQuery
from aiogram_dialog import Dialog, DialogManager, Window
from aiogram_dialog.widgets.kbd import (
    Button,
    Cancel,
    Row,
    ScrollingGroup,
    Select,
    SwitchTo,
)
from aiogram_dialog.widgets.text import Const, Format

from src.api_client import APIClient
from src.states.states import HistorySG


def format_interpretation_simple(data: dict) -> str:
    """Format structured interpretation to HTML"""
    if not data or not isinstance(data, dict):
        return "Нет интерпретации"

    parts = []

    # Psychological meaning
    parts.append("<b>🔮 Психологическое значение</b>")
    for item in data.get("psychological_meaning", []):
        parts.append(f"• {item}")

    # Main symbols
    parts.append("\n<b>🎭 Основные символы</b>")
    for item in data.get("main_symbols", []):
        parts.append(f"• {item}")

    # Life themes connection
    parts.append("\n<b>🌟 Связь с жизненными темами</b>")
    for item in data.get("life_themes_connection", []):
        parts.append(f"• {item}")

    # Previous dreams connection (if exists)
    previous_connection = data.get("previous_dreams_connection", [])
    if previous_connection:
        parts.append("\n<b>🔄 Связь с предыдущими снами</b>")
        for item in previous_connection:
            parts.append(f"• {item}")

    return "\n".join(parts)


def format_recommendations_simple(data: dict) -> str:
    """Format structured recommendations to HTML"""
    if not data or not isinstance(data, dict):
        return "Нет рекомендаций"

    parts = []

    # Reflection questions
    parts.append("<b>❓ Вопросы для рефлексии</b>")
    for item in data.get("reflection_questions", []):
        parts.append(f"• {item}")

    # Practical advice
    parts.append("\n<b>💡 Практические советы</b>")
    for item in data.get("practical_advice", []):
        parts.append(f"• {item}")

    # Exercises
    parts.append("\n<b>🧘 Упражнения</b>")
    for item in data.get("exercises", []):
        parts.append(f"• {item}")

    return "\n".join(parts)


async def get_dreams_list(dialog_manager: DialogManager, **kwargs):
    """Get user's dreams from API"""
    user_id = dialog_manager.event.from_user.id

    # Get dreams via API
    api_client = APIClient()
    try:
        dreams_data = await api_client.get_user_dreams(
            telegram_id=user_id, limit=100
        )
        all_dreams = dreams_data.get("dreams", [])
    except Exception:
        all_dreams = []

    total_dreams = len(all_dreams)

    # Format dreams for display
    formatted_dreams = [
        (
            f"🌙 {d['created_at'][:10]} - {d['dream_text'][:50]}...",
            str(d["id"]),
        )
        for d in all_dreams
    ]

    return {
        "dreams": formatted_dreams,
        "total": total_dreams,
        "has_dreams": total_dreams > 0,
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

    # Format emotions (API returns string, not list)
    emotions = dream.get("emotions") or "Не указаны"

    # Format life themes (API returns string, not list)
    themes = dream.get("life_themes") or "Не указаны"

    # Format recurring (API returns string "Да"/"Нет", not boolean)
    recurring_value = dream.get("recurring")
    if recurring_value == "Да":
        recurring = "Да ✓"
    elif recurring_value == "Нет":
        recurring = "Нет"
    else:
        recurring = "Не указано"

    # Format mode
    mode = dream.get("mode", "short")
    mode_text = (
        "🔍 Развёрнутый анализ" if mode == "detailed" else "⚡ Краткий анализ"
    )

    # Format structured interpretation and recommendations
    interpretation = format_interpretation_simple(
        dream.get("interpretation", {})
    )
    recommendations = format_recommendations_simple(
        dream.get("recommendations", {})
    )

    return {
        "date": dream["created_at"][:16].replace("T", " "),
        "dream_text": dream.get("dream_text", ""),
        "emotions": emotions,
        "themes": themes,
        "recurring": recurring,
        "mode": mode_text,
        "interpretation": interpretation,
        "recommendations": recommendations,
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
        Format(
            "Выбери сон, чтобы посмотреть его разбор:\n", when="has_dreams"
        ),
        Format(
            (
                "<i>У тебя пока нет сохранённых снов.\n"
                "Расскажи мне о своём первом сне!</i>\n"
            ),
            when=lambda data, widget, manager: not data.get("has_dreams"),
        ),
        ScrollingGroup(
            Select(
                Format("{item[0]}"),
                id="dreams_select",
                item_id_getter=lambda x: x[1],
                items="dreams",
                on_click=on_select_dream,
            ),
            id="dreams_scroll",
            width=1,
            height=5,
            hide_on_single_page=True,
            when="has_dreams",
        ),
        Cancel(Const("🏠 Главное меню")),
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
        Format("💡 <b>РЕКОМЕНДАЦИИ ДЛЯ САМОРЕФЛЕКСИИ</b>\n\n"),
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
