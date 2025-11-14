"""Start command handler"""
from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.repositories import UserRepository
from src.texts import WELCOME_TEXT

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    """Handle /start command"""
    user = message.from_user
    
    await message.answer(WELCOME_TEXT)
    
    # TODO: Start onboarding dialog if not completed
    # TODO: Show main menu if onboarding completed
