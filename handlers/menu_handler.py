from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ContextTypes, ConversationHandler
import logging

logger = logging.getLogger(__name__)

# Menu Constants
BTN_VOICE_MODE = "🎤 Ovoz -> Matn"
BTN_TRANSLATE_MODE = "🌐 Tarjimon"
BTN_SOUND_MONITOR = "🔊 Tovush Monitori"
BTN_MEETING_MODE = "👥 Suhbat (Guruh)"

async def show_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show the main menu"""
    keyboard = [
        [KeyboardButton(BTN_VOICE_MODE), KeyboardButton(BTN_TRANSLATE_MODE)],
        [KeyboardButton(BTN_SOUND_MONITOR), KeyboardButton(BTN_MEETING_MODE)]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    await update.message.reply_text(
        "🤖 **ASOSIY MENYU**\n\n"
        "Kerakli bo'limni tanlang:\n\n"
        "🎤 **Ovoz -> Matn**: Ovozli xabar -> Matn\n"
        "🌐 **Tarjimon**: Professional tarjima\n"
        "🔊 **Tovush Monitori**: Atrofdagi xavfli tovushlarni aniqlash\n"
        "👥 **Suhbat (Guruh)**: Bir necha kishi suhbatini matnga o'girish",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

async def handle_menu_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle menu button clicks"""
    text = update.message.text
    
    if text == BTN_VOICE_MODE:
        context.user_data['mode'] = 'transcription'
        await update.message.reply_text(
            "🎤 **Ovozli xabar rejimidasiz**\n\n"
            "Menga ovozli xabar yuboring, men uni matnga aylantirib beraman.",
            parse_mode='Markdown'
        )
        
    elif text == BTN_TRANSLATE_MODE:
        context.user_data['mode'] = 'translation'
        logger.info(f"🔄 Mode set to: translation (User: {update.effective_user.id})")
        from handlers.translation_handler import show_translation_languages
        await show_translation_languages(update, context)

    elif text == BTN_SOUND_MONITOR:
        context.user_data['mode'] = 'sound_monitor'
        await update.message.reply_text(
            "🔊 **TOVUSH MONITORI REJIMIDASIZ**\n\n"
            "Atrofdagi tovushni (masalan: eshik taqillashi, signalizatsiya, chaqaloq yig'isi) 5-10 soniya yozib yuboring.\n\n"
            "🔍 Men uni tahlil qilib, nima ekanligini aytaman.",
            parse_mode='Markdown'
        )
    elif text == BTN_MEETING_MODE:
        context.user_data['mode'] = 'meeting'
        await update.message.reply_text(
            "👥 **SUHBAT (GURUH) REJIMIDASIZ**\n\n"
            "Bu rejimda men guruh suhbatlarini tahlil qilib, kim nima deganini ajratishga harakat qilaman.\n\n"
            "🎤 Ovozli xabar yuboring.",
            parse_mode='Markdown'
        )
