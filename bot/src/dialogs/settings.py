from aiogram.types import CallbackQuery
from aiogram_dialog import Dialog, DialogManager, Window
from aiogram_dialog.widgets.kbd import Button, Group, Row, Start, SwitchTo
from aiogram_dialog.widgets.text import Const, Format

from src.api_client import APIClient
from src.states.states import MainMenuSG, SettingsSG


# Доступные голоса
AVAILABLE_VOICES = {
    "Nec_24000": "👩 Женский голос",
    "Bys_24000": "👨 Мужской голос",
}


async def get_settings_data(dialog_manager: DialogManager, **kwargs):
    """Get user settings data for main settings menu"""
    return {}


async def get_voice_settings_data(dialog_manager: DialogManager, **kwargs):
    """Get voice settings data"""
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
        await callback.answer(f"✅ Установлен: {voice_name}")
        
        # Refresh the window to update current voice display
        await manager.switch_to(SettingsSG.voice)
    except Exception as e:
        await callback.answer(f"❌ Ошибка: {str(e)}")


# Dialog definition
settings_dialog = Dialog(
    # Main settings window
    Window(
        Const("⚙️ <b>НАСТРОЙКИ</b>\n"),
        Group(
            SwitchTo(
                Const("🎙️ Озвучивание"),
                id="to_voice_settings",
                state=SettingsSG.voice,
            ),
            width=1,
        ),
        Row(
            Start(
                Const("🏠 Главное меню"),
                id="to_menu",
                state=MainMenuSG.menu,
            ),
        ),
        state=SettingsSG.main,
        getter=get_settings_data,
    ),
    # Voice settings window
    Window(
        Const("🎙️ <b>ОЗВУЧИВАНИЕ</b>\n"),
        Format("<b>Текущий голос:</b> {current_voice}\n"),
        Row(
            Button(
                Const("👩 Женский голос"),
                id="voice_Nec_24000",
                on_click=on_select_voice,
            ),
            Button(
                Const("👨 Мужской голос"),
                id="voice_Bys_24000",
                on_click=on_select_voice,
            ),
        ),
        Row(
            SwitchTo(
                Const("◀️ Назад"),
                id="back_to_settings",
                state=SettingsSG.main,
            ),
        ),
        state=SettingsSG.voice,
        getter=get_voice_settings_data,
    ),
)
