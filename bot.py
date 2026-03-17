"""
Signify AI - Professional Speech-to-Text Telegram Bot
Version: 2.0.0 (Stability Edition)
"""

import logging
import os
import shutil
from logging.handlers import RotatingFileHandler
from datetime import datetime
from pathlib import Path
from telegram import Update, BotCommand
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler, PicklePersistence

# Configuration & Handlers
from config.settings import TELEGRAM_BOT_TOKEN, VERSION, TEMP_DIR
from handlers.menu_handler import show_main_menu, handle_menu_choice, BTN_VOICE_MODE, BTN_TRANSLATE_MODE, BTN_SOUND_MONITOR, BTN_MEETING_MODE
from handlers.voice_handler import handle_voice
from handlers.translation_handler import handle_translation_callback, handle_text_message
from handlers.avatar_handler import handle_avatar_callback

# Configure professional logging with rotation
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        RotatingFileHandler('signify_ai.log', maxBytes=10*1024*1024, backupCount=5),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def startup_cleanup():
    """Clean up any orphaned temp files on startup"""
    try:
        if TEMP_DIR.exists():
            for item in TEMP_DIR.iterdir():
                if item.is_file():
                    item.unlink()
            logger.info("🧹 Startup cleanup: temp_audio cleared.")
    except Exception as e:
        logger.error(f"⚠️ Cleanup failed: {e}")

async def post_init(application):
    """Actions to perform after bot initialization"""
    # 1. Clear temp files
    startup_cleanup()
    
    # 2. Set bot commands
    commands = [
        BotCommand("start", "Bootni boshlash (Asosiy Menyu)"),
        BotCommand("help", "Yordam va qo'llanma")
    ]
    await application.bot.set_my_commands(commands)
    logger.info("✅ Bot stability initialization complete.")

def main():
    """Main entry point"""
    logger.info("=" * 70)
    logger.info("🚀 SIGNIFY AI BOT ISHGA TUSHMOQDA...")
    logger.info("=" * 70)
    
    # Create application with persistence
    persistence = PicklePersistence(filepath="bot_persistence.pickle")
    
    application = (
        ApplicationBuilder()
        .token(TELEGRAM_BOT_TOKEN)
        .persistence(persistence)
        .post_init(post_init)
        .build()
    )
    
    # Register handlers
    application.add_handler(CommandHandler("start", show_main_menu))
    application.add_handler(CallbackQueryHandler(handle_translation_callback, pattern='^trans_'))
    application.add_handler(CallbackQueryHandler(handle_avatar_callback, pattern='^sign_'))
    application.add_handler(MessageHandler(filters.VOICE, handle_voice))
    
    # Menu Choice handler
    menu_buttons = [BTN_VOICE_MODE, BTN_TRANSLATE_MODE, BTN_SOUND_MONITOR, BTN_MEETING_MODE]
    application.add_handler(MessageHandler(filters.Text(menu_buttons), handle_menu_choice))
    
    # Text message handler (non-menu)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND & ~filters.Text(menu_buttons), handle_text_message))
    
    # Start bot
    logger.info("✅ Bot muvaffaqiyatli ishga tushdi!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("\n⏹️  BOT TO'XTATILDI")
