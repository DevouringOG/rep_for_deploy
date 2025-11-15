"""Dream analysis display dialog"""
from aiogram.types import CallbackQuery
from aiogram_dialog import Dialog, Window, DialogManager
from aiogram_dialog.widgets.text import Const, Format
from aiogram_dialog.widgets.kbd import Button, Row, Column, SwitchTo, Cancel

from src.states.states import DreamAnalysisSG, MainMenuSG
from src.database.repositories import DreamRepository


async def get_analysis_data(dialog_manager: DialogManager, **kwargs):
    """Get analysis result data"""
    result = dialog_manager.start_data.get("result", {})
    
    return {
        "summary": result.get("summary", "Анализ не найден"),
        "interpretation": result.get("interpretation", "Интерпретация не найдена"),
        "recommendations": result.get("recommendations", "Рекомендации не найдены"),
    }


# Rating handlers
async def on_rate(callback: CallbackQuery, button: Button, manager: DialogManager):
    """Handle rating"""
    rating = int(button.widget_id.split("_")[1])
    
    # Save rating to database
    dream_id = manager.dialog_data.get("dream_id")
    session = manager.middleware_data.get("session")
    
    if dream_id and session:
        dream_repo = DreamRepository(session)
        await dream_repo.update_rating(dream_id, rating)
    
    await callback.answer(f"Спасибо за оценку! ({rating}/5)")
    
    # Go to main menu
    await manager.start(MainMenuSG.menu)


# Dialog definition
analysis_dialog = Dialog(
    # Window 1: Summary
    Window(
        Const("📝 **Краткий разбор**\n\n"),
        Format("{summary}"),
        Row(
            SwitchTo(
                Const("🧠 Психологическая интерпретация"),
                id="to_interpretation",
                state=DreamAnalysisSG.interpretation,
            ),
        ),
        Row(
            SwitchTo(
                Const("💡 Рекомендации"),
                id="to_recommendations",
                state=DreamAnalysisSG.recommendations,
            ),
        ),
        state=DreamAnalysisSG.summary,
        getter=get_analysis_data,
    ),
    
    # Window 2: Interpretation
    Window(
        Const("🧠 **Психологическая интерпретация**\n\n"),
        Format("{interpretation}"),
        Row(
            SwitchTo(
                Const("◀️ Саммари"),
                id="to_summary",
                state=DreamAnalysisSG.summary,
            ),
            SwitchTo(
                Const("💡 Рекомендации"),
                id="to_recommendations",
                state=DreamAnalysisSG.recommendations,
            ),
        ),
        state=DreamAnalysisSG.interpretation,
        getter=get_analysis_data,
    ),
    
    # Window 3: Recommendations
    Window(
        Const("💡 **Рекомендации**\n\n"),
        Format("{recommendations}"),
        Row(
            SwitchTo(
                Const("◀️ Психологическая интерпретация"),
                id="to_interpretation",
                state=DreamAnalysisSG.interpretation,
            ),
        ),
        Row(
            SwitchTo(
                Const("✅ Завершить"),
                id="to_rating",
                state=DreamAnalysisSG.rating,
            ),
        ),
        state=DreamAnalysisSG.recommendations,
        getter=get_analysis_data,
    ),
    
    # Window 4: Rating
    Window(
        Const("⭐ **Оцени разбор**\n\nПомоги нам стать лучше!"),
        Row(
            Button(Const("1"), id="rate_1", on_click=on_rate),
            Button(Const("2"), id="rate_2", on_click=on_rate),
            Button(Const("3"), id="rate_3", on_click=on_rate),
            Button(Const("4"), id="rate_4", on_click=on_rate),
            Button(Const("5"), id="rate_5", on_click=on_rate),
        ),
        state=DreamAnalysisSG.rating,
    ),
)
