
from aiogram.types import CallbackQuery
from aiogram_dialog import Dialog, DialogManager, Window
from aiogram_dialog.widgets.kbd import Button, Column, Start
from aiogram_dialog.widgets.text import Const, Format

from src.states.states import AboutSG, DreamCollectionSG, HistorySG, MainMenuSG

MAIN_MENU_TEXT = """
🌙 <b>Главное меню</b>

Привет, {name}! Выбери действие:

"""


async def get_menu_data(dialog_manager: DialogManager, **kwargs):
    """Get user data for menu"""
    user = dialog_manager.event.from_user
    return {
        "name": user.first_name or user.username or "друг",
    }


async def on_exit(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Handle exit from bot"""
    await callback.message.answer(
        "👋 <b>До свидания!</b>\n\n"
        "Буду рад снова помочь тебе с толкованием снов.\n\n"
        "<i>Для возврата нажми</i> /start"
    )
    await manager.done()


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
            Button(
                Const("❌ Выйти"),
                id="exit",
                on_click=on_exit,
            ),
        ),
        state=MainMenuSG.menu,
        getter=get_menu_data,
    ),
)
