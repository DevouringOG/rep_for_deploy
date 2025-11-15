from aiogram.types import CallbackQuery
from aiogram_dialog import Dialog, DialogManager, Window
from aiogram_dialog.widgets.kbd import Button, Column, Start
from aiogram_dialog.widgets.text import Const

from src.states.states import AboutSG, DreamCollectionSG, HistorySG, MainMenuSG
from src.texts import WELCOME_TEXT


main_menu_dialog = Dialog(
    Window(
        Const(WELCOME_TEXT),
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
    ),
)
