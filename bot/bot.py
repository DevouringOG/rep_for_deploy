import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram_dialog import setup_dialogs

from config import settings
from src.database.engine import init_db, async_session_maker
from src.handlers import start_router
from src.middlewares import DbSessionMiddleware
from src.dialogs import (
    main_menu_dialog,
    onboarding_dialog,
    dream_collection_dialog,
    analysis_dialog,
    history_dialog,
    about_dialog,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


async def main():
    """Main bot entry point"""
    
    # Initialize database
    logger.info("Initializing database...")
    await init_db()
    
    # Initialize bot and dispatcher
    bot = Bot(
        token=settings.telegram_bot_token.get_secret_value(),
        default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN),
    )
    
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # Setup database middleware
    dp.update.middleware(DbSessionMiddleware())
    
    # Setup aiogram_dialog
    setup_dialogs(dp)
    
    # Register handlers
    dp.include_router(start_router)
    
    # Register dialogs
    dp.include_router(main_menu_dialog)
    dp.include_router(onboarding_dialog)
    dp.include_router(dream_collection_dialog)
    dp.include_router(analysis_dialog)
    dp.include_router(history_dialog)
    dp.include_router(about_dialog)
    
    logger.info("Bot started!")
    
    # Start polling or webhook
    if settings.webhook_url:
        # Webhook mode
        logger.info(f"Using webhook mode: {settings.webhook_url}")
        await bot.set_webhook(
            url=f"{settings.webhook_url}{settings.webhook_path}",
            drop_pending_updates=True,
        )
        # TODO: Setup webhook app
    else:
        # Polling mode
        logger.info("Using polling mode")
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped!")
