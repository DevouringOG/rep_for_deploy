"""About bot dialog"""
from aiogram.types import CallbackQuery
from aiogram_dialog import Dialog, Window, DialogManager
from aiogram_dialog.widgets.text import Const
from aiogram_dialog.widgets.kbd import Button, Cancel

from src.states.states import AboutSG
from src.texts import ABOUT_TEXT


async def on_back(callback: CallbackQuery, button: Button, manager: DialogManager):
    """Back to menu"""
    await manager.done()


about_dialog = Dialog(
    Window(
        Const(ABOUT_TEXT),
        Cancel(Const("◀️ Назад в меню")),
        state=AboutSG.info,
    ),
)
