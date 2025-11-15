"""Start command handler"""
from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram_dialog import DialogManager, StartMode

from src.database.repositories import UserRepository
from src.texts import WELCOME_TEXT
from src.states.states import OnboardingSG, MainMenuSG

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, dialog_manager: DialogManager, session):
    """Handle /start command"""
    user = message.from_user
    
    # Check if user completed onboarding
    user_repo = UserRepository(session)
    user_data = await user_repo.get_or_create(
        telegram_id=user.id,
        username=user.username,
    )
    
    if user_data.onboarding_completed:
        # Go to main menu
        await dialog_manager.start(MainMenuSG.menu, mode=StartMode.RESET_STACK)
    else:
        # Start onboarding
        await message.answer(WELCOME_TEXT)
        await dialog_manager.start(OnboardingSG.save_consent, mode=StartMode.RESET_STACK)
