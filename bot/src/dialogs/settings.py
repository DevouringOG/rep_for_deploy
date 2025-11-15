from aiogram.types import CallbackQuery
from aiogram_dialog import Dialog, DialogManager, Window
from aiogram_dialog.widgets.kbd import Button, Group, Row, Start
from aiogram_dialog.widgets.text import Const, Format

from src.api_client import APIClient
from src.states.states import MainMenuSG, SettingsSG


# Доступные голоса
AVAILABLE_VOICES = {
    "Nec_24000": "👩 Женский голос (Natalya)",
    "Bys_24000": "👨 Мужской голос (Boris)",
}


async def get_settings_data(dialog_manager: DialogManager, **kwargs):
    """Get user settings data"""
    api_client = APIClient()
    telegram_id = dialog_manager.event.from_user.id
    
    try:
        user_data = await api_client.get_user(telegram_id)
        current_voice = user_data.get("voice_preference", "Nec_24000")
        voice_name = AVAILABLE_VOICES.get(current_voice, "Неизвестный")
    except Exception:
        current_voice = "Nec_24000"
        voice_name = AVAILABLE_VOICES["Nec_24000"]
    
    return {
        "current_voice": voice_name,
    }


async def on_select_voice(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Handle voice selection"""
    voice_id = button.widget_id.replace("voice_", "")
    
    api_client = APIClient()
    telegram_id = callback.from_user.id
    
    try:
        await api_client.update_voice_preference(telegram_id, voice_id)
        voice_name = AVAILABLE_VOICES.get(voice_id, voice_id)
        await callback.answer(f"✅ Установлен голос: {voice_name}")
    except Exception as e:
        await callback.answer(f"❌ Ошибка: {str(e)}")


# Dialog definition
settings_dialog = Dialog(
    # Main settings window
    Window(
        Const("⚙️ <b>НАСТРОЙКИ</b>\n"),
        Format("Текущий голос для озвучивания: {current_voice}\n"),
        Const("<b>Выберите голос для озвучивания:</b>"),
        Group(
            Button(
                Const("👩 Женский голос (Natalya)"),
                id="voice_Nec_24000",
                on_click=on_select_voice,
            ),
            Button(
                Const("👨 Мужской голос (Boris)"),
                id="voice_Bys_24000",
                on_click=on_select_voice,
            ),
            width=1,
        ),
        Row(
            Start(
                Const("🏠 В главное меню"),
                id="to_menu",
                state=MainMenuSG.menu,
            ),
        ),
        state=SettingsSG.main,
        getter=get_settings_data,
    ),
)
