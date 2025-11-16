from aiogram.types import CallbackQuery, Message
from aiogram_dialog import Dialog, DialogManager, Window
from aiogram_dialog.widgets.input import TextInput
from aiogram_dialog.widgets.kbd import Button, Row, SwitchTo
from aiogram_dialog.widgets.text import Const

from src.api_client import APIClient
from src.states.states import MainMenuSG, OnboardingSG
from src.texts import WELCOME_TEXT

ASK_NAME_TEXT = """
👤 <b>Как я могу к тебе обращаться?</b>

Напиши своё имя.
"""

ASK_AGE_TEXT = """
🎂 <b>Укажи свой возраст</b>

Это поможет лучше интерпретировать сны.
"""


# Data getters
async def get_onboarding_data(dialog_manager: DialogManager, **kwargs):
    """Get onboarding data"""
    return {
        "name": dialog_manager.dialog_data.get("name", "друг"),
    }


# Text input handlers
async def on_name_input(
    message: Message, widget: TextInput, manager: DialogManager, text: str
):
    """Handle name input"""
    if len(text) > 50:
        await message.answer("❌ Имя слишком длинное. Максимум 50 символов.")
        return

    manager.dialog_data["name"] = text
    await manager.switch_to(OnboardingSG.ask_age)


async def on_skip_name(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Skip name"""
    manager.dialog_data["name"] = None
    await manager.switch_to(OnboardingSG.ask_age)


async def on_age_input(
    message: Message, widget: TextInput, manager: DialogManager, text: str
):
    """Handle age input"""
    try:
        age = int(text)
        if age < 10 or age > 100:
            await message.answer(
                "❌ Пожалуйста, укажи возраст от 10 до 100 лет."
            )
            return

        manager.dialog_data["age"] = age

        # Save to database
        await save_user_profile(manager)

        # Go to main menu
        await manager.start(MainMenuSG.menu)

    except ValueError:
        await message.answer("❌ Пожалуйста, введи число.")


async def on_skip_age(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Skip age"""
    manager.dialog_data["age"] = None

    # Save to database
    await save_user_profile(manager)

    # Go to main menu
    await manager.start(MainMenuSG.menu)


async def save_user_profile(manager: DialogManager):
    """Save user profile via API"""
    user_id = manager.event.from_user.id
    username = manager.event.from_user.username
    api_client = APIClient()

    try:
        await api_client.update_user(
            telegram_id=user_id,
            username=username,
            nickname=manager.dialog_data.get("name"),
            age=manager.dialog_data.get("age"),
            can_save_dreams=True,  # Всегда разрешено
            can_process_voice=True,  # Всегда разрешено
            onboarding_completed=True,
        )
    except Exception as e:
        # Log error but don't block user
        print(f"Error saving user profile: {e}")


# Dialog definition
onboarding_dialog = Dialog(
    # Window 0: Welcome screen
    Window(
        Const(WELCOME_TEXT),
        SwitchTo(
            Const("🚀 Начать"),
            id="start_onboarding",
            state=OnboardingSG.ask_name,
        ),
        state=OnboardingSG.welcome,
    ),
    # Window 1: Ask name
    Window(
        Const(ASK_NAME_TEXT),
        TextInput(
            id="name_input",
            on_success=on_name_input,
        ),
        Button(Const("⏭️ Пропустить"), id="skip_name", on_click=on_skip_name),
        state=OnboardingSG.ask_name,
    ),
    # Window 2: Ask age
    Window(
        Const(ASK_AGE_TEXT),
        TextInput(
            id="age_input",
            on_success=on_age_input,
        ),
        Row(
            SwitchTo(
                Const("◀️ Назад"),
                id="back_to_name",
                state=OnboardingSG.ask_name,
            ),
            Button(
                Const("⏭️ Пропустить"),
                id="skip_age",
                on_click=on_skip_age,
            ),
        ),
        state=OnboardingSG.ask_age,
        getter=get_onboarding_data,
    ),
)
