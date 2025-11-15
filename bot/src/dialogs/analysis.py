from aiogram.types import CallbackQuery
from aiogram_dialog import Dialog, DialogManager, Window
from aiogram_dialog.widgets.kbd import Button, Cancel, Row, Start, SwitchTo
from aiogram_dialog.widgets.text import Const, Format

from src.api_client import APIClient
from src.states.states import DreamAnalysisSG, MainMenuSG
from src.texts import PROCESSING_TEXT


async def get_analysis_data(dialog_manager: DialogManager, **kwargs):
    """Get analysis result data"""
    result = dialog_manager.start_data.get("result", {})
    mode = dialog_manager.start_data.get("mode", "short")
    
    # Button text based on current mode
    mode_switch_text = (
        "🔍 Развернутый анализ" if mode == "short" 
        else "⚡ Краткий анализ"
    )

    return {
        "summary": result.get("summary", "Анализ не найден"),
        "interpretation": result.get(
            "interpretation", "Интерпретация не найдена"
        ),
        "recommendations": result.get(
            "recommendations", "Рекомендации не найдены"
        ),
        "mode": mode,
        "mode_switch_text": mode_switch_text,
    }


async def on_switch_mode(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Switch between short and detailed analysis mode"""
    # Get current data
    current_mode = manager.start_data.get("mode", "short")
    dream_id = manager.start_data.get("dream_id")
    
    if not dream_id:
        await callback.answer("❌ Не удалось найти сон для переанализа")
        return
    
    # Determine new mode
    new_mode = "detailed" if current_mode == "short" else "short"
    
    # Show processing message
    await manager.event.answer(PROCESSING_TEXT)
    
    # Call API to reanalyze with new mode
    api_client = APIClient()
    try:
        # Update dream with reanalysis (PATCH endpoint triggers reanalysis)
        updated_dream = await api_client.update_dream(
            dream_id=dream_id,
            mode=new_mode,
        )
        
        # Extract result
        result = {
            "summary": updated_dream.get("summary"),
            "interpretation": updated_dream.get("interpretation"),
            "recommendations": updated_dream.get("recommendations"),
        }
        
        # Update dialog data
        manager.start_data["result"] = result
        manager.start_data["mode"] = new_mode
        
        mode_text = "развернутый" if new_mode == "detailed" else "краткий"
        await callback.answer(f"✅ Переключено на {mode_text} анализ!")
        
        # Return to summary
        await manager.switch_to(DreamAnalysisSG.summary)
        
    except Exception as e:
        await callback.answer(f"❌ Ошибка при анализе: {str(e)}")



# Dialog definition
analysis_dialog = Dialog(
    # Window 1: Summary
    Window(
        Const("📋 <b>КРАТКОЕ СОДЕРЖАНИЕ СНА</b>\n"),
        Format("{summary}\n"),
        Row(
            SwitchTo(
                Const("🧠 Интерпретация"),
                id="to_interpretation",
                state=DreamAnalysisSG.interpretation,
            ),
            SwitchTo(
                Const("💡 Рекомендации"),
                id="to_recommendations",
                state=DreamAnalysisSG.recommendations,
            ),
        ),
        Button(
            Format("{mode_switch_text}"),
            id="switch_mode",
            on_click=on_switch_mode,
        ),
        Start(
            Const("🏠 В главное меню"),
            id="to_menu",
            state=MainMenuSG.menu,
        ),
        state=DreamAnalysisSG.summary,
        getter=get_analysis_data,
    ),
    # Window 2: Interpretation
    Window(
        Const("🧠 <b>ПСИХОЛОГИЧЕСКАЯ ИНТЕРПРЕТАЦИЯ</b>\n"),
        Format("{interpretation}\n"),
        Row(
            SwitchTo(
                Const("📋 Содержание сна"),
                id="to_summary",
                state=DreamAnalysisSG.summary,
            ),
            SwitchTo(
                Const("💡 Рекомендации"),
                id="to_recommendations",
                state=DreamAnalysisSG.recommendations,
            ),
        ),
        Button(
            Format("{mode_switch_text}"),
            id="switch_mode_interp",
            on_click=on_switch_mode,
        ),
        Start(
            Const("🏠 В главное меню"),
            id="to_menu",
            state=MainMenuSG.menu,
        ),
        state=DreamAnalysisSG.interpretation,
        getter=get_analysis_data,
    ),
    # Window 3: Recommendations
    Window(
        Const("💡 <b>РЕКОМЕНДАЦИИ</b>\n"),
        Format("{recommendations}\n"),
        Row(
            SwitchTo(
                Const("📋 Содержание сна"),
                id="to_summary",
                state=DreamAnalysisSG.summary,
            ),
            SwitchTo(
                Const("🧠 Интерпретация"),
                id="to_interpretation",
                state=DreamAnalysisSG.interpretation,
            ),
        ),
        Button(
            Format("{mode_switch_text}"),
            id="switch_mode_rec",
            on_click=on_switch_mode,
        ),
        Start(
            Const("🏠 В главное меню"),
            id="to_menu",
            state=MainMenuSG.menu,
        ),
        state=DreamAnalysisSG.recommendations,
        getter=get_analysis_data,
    ),
)
