"""Main menu dialog"""
from aiogram.types import CallbackQuery
from aiogram_dialog import Dialog, Window, DialogManager
from aiogram_dialog.widgets.text import Const, Format
from aiogram_dialog.widgets.kbd import Button, Column, Start

from src.states.states import MainMenuSG, DreamCollectionSG, HistorySG, AboutSG


MAIN_MENU_TEXT = """
🌙 **Главное меню**

Выбери действие:
"""


async def get_menu_data(dialog_manager: DialogManager, **kwargs):
    """Get user data for menu"""
    user = dialog_manager.event.from_user
    return {
        "name": user.first_name or user.username or "друг",
    }


main_menu_dialog = Dialog(
    Window(
        Format(MAIN_MENU_TEXT),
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
            Start(
                Const("ℹ️ О боте"),
                id="about",
                state=AboutSG.info,
            ),
        ),
        state=MainMenuSG.menu,
        getter=get_menu_data,
    ),
)
