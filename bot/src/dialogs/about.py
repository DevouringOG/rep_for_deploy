
from aiogram.types import CallbackQuery
from aiogram_dialog import Dialog, DialogManager, Window
from aiogram_dialog.widgets.kbd import Button, Start
from aiogram_dialog.widgets.text import Const

from src.states.states import AboutSG, MainMenuSG
from src.texts import ABOUT_TEXT


about_dialog = Dialog(
    Window(
        Const(ABOUT_TEXT),
        Start(
            Const("🏠 Главное меню"),
            id="to_menu",
            state=MainMenuSG.menu,
        ),
        state=AboutSG.info,
    ),
)
