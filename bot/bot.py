import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram_dialog import setup_dialogs

from config import settings
from src.database.engine import init_db
from src.handlers import start_router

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
    
    # Setup aiogram_dialog
    setup_dialogs(dp)
    
    # Register handlers
    dp.include_router(start_router)
    
    # TODO: Register dialogs
    # from src.dialogs import register_all_dialogs
    # register_all_dialogs(dp)
    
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
