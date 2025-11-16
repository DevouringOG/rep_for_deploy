from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from aiogram_dialog import DialogManager, StartMode

from src.api_client import APIClient
from src.states.states import AboutSG, MainMenuSG, OnboardingSG

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, dialog_manager: DialogManager):
    """Handle /start command"""
    user = message.from_user
    api_client = APIClient()

    # Get or create user via API
    try:
        user_data = await api_client.create_or_get_user(
            telegram_id=user.id,
            username=user.username,
        )

        if user_data.get("onboarding_completed"):
            # Go to main menu
            await dialog_manager.start(
                MainMenuSG.menu, mode=StartMode.RESET_STACK
            )
        else:
            # Start onboarding with welcome screen
            await dialog_manager.start(
                OnboardingSG.welcome, mode=StartMode.RESET_STACK
            )
    except Exception as e:
        await message.answer(f"❌ Ошибка подключения к серверу: {str(e)}")


@router.message(Command("about"))
async def cmd_about(message: Message, dialog_manager: DialogManager):
    """Handle /about command - opens About dialog"""
    await dialog_manager.start(AboutSG.info, mode=StartMode.RESET_STACK)
