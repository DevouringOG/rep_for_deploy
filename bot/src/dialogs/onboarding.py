"""Onboarding dialog - consents and profile"""
from aiogram.types import CallbackQuery, Message
from aiogram_dialog import Dialog, Window, DialogManager
from aiogram_dialog.widgets.text import Const, Format
from aiogram_dialog.widgets.kbd import Button, Row
from aiogram_dialog.widgets.input import TextInput

from src.states.states import OnboardingSG, MainMenuSG
from src.database.repositories import UserRepository
from src.texts import CONSENT_SAVE_TEXT, CONSENT_VOICE_TEXT


ASK_NAME_TEXT = """
👤 **Как я могу к тебе обращаться?**

Напиши своё имя или никнейм.
"""

ASK_AGE_TEXT = """
🎂 **Укажи свой возраст**

Это поможет лучше интерпретировать сны.
"""


# Data getters
async def get_onboarding_data(dialog_manager: DialogManager, **kwargs):
    """Get onboarding data"""
    return {
        "name": dialog_manager.dialog_data.get("name", "друг"),
    }


# Button handlers
async def on_save_yes(callback: CallbackQuery, button: Button, manager: DialogManager):
    """Save dreams consent - Yes"""
    manager.dialog_data["save_dreams"] = True
    await manager.switch_to(OnboardingSG.voice_consent)


async def on_save_no(callback: CallbackQuery, button: Button, manager: DialogManager):
    """Save dreams consent - No"""
    manager.dialog_data["save_dreams"] = False
    await manager.switch_to(OnboardingSG.voice_consent)


async def on_voice_yes(callback: CallbackQuery, button: Button, manager: DialogManager):
    """Voice consent - Yes"""
    manager.dialog_data["voice_allowed"] = True
    await manager.switch_to(OnboardingSG.ask_name)


async def on_voice_no(callback: CallbackQuery, button: Button, manager: DialogManager):
    """Voice consent - No"""
    manager.dialog_data["voice_allowed"] = False
    await manager.switch_to(OnboardingSG.ask_name)


# Text input handlers
async def on_name_input(message: Message, widget: TextInput, manager: DialogManager, text: str):
    """Handle name input"""
    if len(text) > 50:
        await message.answer("❌ Имя слишком длинное. Максимум 50 символов.")
        return
    
    manager.dialog_data["name"] = text
    await manager.switch_to(OnboardingSG.ask_age)


async def on_skip_name(callback: CallbackQuery, button: Button, manager: DialogManager):
    """Skip name"""
    manager.dialog_data["name"] = None
    await manager.switch_to(OnboardingSG.ask_age)


async def on_age_input(message: Message, widget: TextInput, manager: DialogManager, text: str):
    """Handle age input"""
    try:
        age = int(text)
        if age < 10 or age > 100:
            await message.answer("❌ Пожалуйста, укажи возраст от 10 до 100 лет.")
            return
        
        manager.dialog_data["age"] = age
        
        # Save to database
        await save_user_profile(manager)
        
        # Go to main menu
        await manager.start(MainMenuSG.menu)
        
    except ValueError:
        await message.answer("❌ Пожалуйста, введи число.")


async def on_skip_age(callback: CallbackQuery, button: Button, manager: DialogManager):
    """Skip age"""
    manager.dialog_data["age"] = None
    
    # Save to database
    await save_user_profile(manager)
    
    # Go to main menu
    await manager.start(MainMenuSG.menu)


async def save_user_profile(manager: DialogManager):
    """Save user profile to database"""
    user_id = manager.event.from_user.id
    username = manager.event.from_user.username
    session = manager.middleware_data.get("session")
    
    if session:
        user_repo = UserRepository(session)
        
        await user_repo.get_or_create(
            telegram_id=user_id,
            username=username,
            nickname=manager.dialog_data.get("name"),
            age=manager.dialog_data.get("age"),
            save_permission=manager.dialog_data.get("save_dreams", False),
            voice_permission=manager.dialog_data.get("voice_allowed", False),
            onboarding_completed=True,
        )


# Dialog definition
onboarding_dialog = Dialog(
    # Window 1: Save dreams consent
    Window(
        Const(CONSENT_SAVE_TEXT),
        Row(
            Button(Const("✅ Да"), id="save_yes", on_click=on_save_yes),
            Button(Const("❌ Нет"), id="save_no", on_click=on_save_no),
        ),
        state=OnboardingSG.save_consent,
    ),
    
    # Window 2: Voice consent
    Window(
        Const(CONSENT_VOICE_TEXT),
        Row(
            Button(Const("✅ Да"), id="voice_yes", on_click=on_voice_yes),
            Button(Const("❌ Нет"), id="voice_no", on_click=on_voice_no),
        ),
        state=OnboardingSG.voice_consent,
    ),
    
    # Window 3: Ask name
    Window(
        Const(ASK_NAME_TEXT),
        TextInput(
            id="name_input",
            on_success=on_name_input,
        ),
        Button(Const("⏭️ Пропустить"), id="skip_name", on_click=on_skip_name),
        state=OnboardingSG.ask_name,
    ),
    
    # Window 4: Ask age
    Window(
        Const(ASK_AGE_TEXT),
        TextInput(
            id="age_input",
            on_success=on_age_input,
        ),
        Button(Const("⏭️ Пропустить"), id="skip_age", on_click=on_skip_age),
        state=OnboardingSG.ask_age,
        getter=get_onboarding_data,
    ),
)
