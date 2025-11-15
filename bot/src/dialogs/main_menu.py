from aiogram.types import CallbackQuery
from aiogram_dialog import Dialog, DialogManager, Window
from aiogram_dialog.widgets.kbd import Button, Column, Start, Row
from aiogram_dialog.widgets.text import Const, Format

from src.api_client import APIClient
from src.states.states import AboutSG, DreamCollectionSG, HistorySG, MainMenuSG, SettingsSG
from src.texts import WELCOME_TEXT


async def get_user_data(dialog_manager: DialogManager, **kwargs):
    """Get user data for personalized greeting"""
    user_id = dialog_manager.event.from_user.id
    username = dialog_manager.event.from_user.username or "друг"
    
    # Try to get user profile from API
    api_client = APIClient()
    try:
        user = await api_client.get_user(telegram_id=user_id)
        # Priority: nickname (from onboarding) > first_name > username
        display_name = user.get("nickname") or user.get("first_name") or username
    except Exception:
        # Fallback to username if API fails
        display_name = username
    
    return {
        "user_name": display_name,
        "welcome_text": WELCOME_TEXT,
    }


main_menu_dialog = Dialog(
    Window(
        Format("👋 <b>Привет, {user_name}!</b>"),
        Format("{welcome_text}"),
        Column(
            Start(
                Const("✨ Новый сон"),
                id="new_dream",
                state=DreamCollectionSG.collect_dream,
            ),
            Start(
                Const("📚 История снов"),
                id="history",
                state=HistorySG.list,
            ),
        ),
            Row(
                Start(
                    Const("⚙️ Настройки"),
                    id="settings",
                    state=SettingsSG.main,
                ),
                Start(
                    Const("ℹ️ О боте"),
                    id="about",
                    state=AboutSG.info,
                ),
            ),
        getter=get_user_data,
        state=MainMenuSG.menu,
    ),
)
