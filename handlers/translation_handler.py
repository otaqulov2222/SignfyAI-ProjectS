from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from services import get_groq_service
import logging

logger = logging.getLogger(__name__)

# Language Pairs
LANG_PAIRS = {
    'uz_ru': "🇺🇿 UZ -> 🇷🇺 RU",
    'ru_uz': "🇷🇺 RU -> 🇺🇿 UZ",
    'uz_en': "🇺🇿 UZ -> 🇬🇧 EN",
    'en_uz': "🇬🇧 EN -> 🇺🇿 UZ"
}

async def show_translation_languages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show translation language options"""
    keyboard = [
        [InlineKeyboardButton("🇺🇿 UZ -> 🇷🇺 RU", callback_data='trans_uz_ru'),
         InlineKeyboardButton("🇷🇺 RU -> 🇺🇿 UZ", callback_data='trans_ru_uz')],
        [InlineKeyboardButton("🇺🇿 UZ -> 🇬🇧 EN", callback_data='trans_uz_en'),
         InlineKeyboardButton("🇬🇧 EN -> 🇺🇿 UZ", callback_data='trans_en_uz')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "🌐 **TARJIMON REJIMI**\n\n"
        "Tarjima yo'nalishini tanlang:",
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

async def handle_translation_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle language selection"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    if data.startswith('trans_'):
        lang_pair = data.replace('trans_', '')
        context.user_data['trans_lang'] = lang_pair
        context.user_data['mode'] = 'translation'
        
        direction = LANG_PAIRS.get(lang_pair, "Noma'lum")
        logger.info(f"🔄 Callback: Mode=translation, Lang={lang_pair} (User: {update.effective_user.id})")
        
        await query.edit_message_text(
            f"✅ **Tanlandi: {direction}**\n\n"
            "Endi matn yuboring, men tarjima qilaman.\n"
            "_(Boshqa tilga o'tish uchun '🌐 Tarjimon' tugmasini bosing)_",
            parse_mode='Markdown'
        )

async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text messages based on mode"""
    mode = context.user_data.get('mode', 'transcription')
    logger.info(f"📩 Text Message received. Mode: {mode} (User: {update.effective_user.id})")
    
    if mode == 'translation':
        lang_pair = context.user_data.get('trans_lang', 'uz_ru')
        source, target = lang_pair.split('_')
        
        text = update.message.text
        
        # Send typing action
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action='typing')
        
        groq_service = get_groq_service()
        translated_text = await groq_service.translate_text(text, source_lang=source, target_lang=target)
        
        # Save to DB
        try:
            from services.stats_service import get_stats_service
            stats_service = get_stats_service()
            stats_service.add_translation(
                user_id=update.effective_user.id,
                source_text=text,
                target_text=translated_text,
                source_lang=source,
                target_lang=target
            )
        except Exception as e:
            logger.error(f"❌ Translation Stats Error: {e}")
        
        # Send response safely
        try:
            # Use HTML for better stability with AI-generated text
            safe_text = translated_text.replace("<", "&lt;").replace(">", "&gt;")
            html_msg = f"🤖 <b>AI Tarjima ({lang_pair.upper()}):</b>\n\n"\
                      f"<code>{safe_text}</code>"
            
            await update.message.reply_text(html_msg, parse_mode='HTML')
            logger.info(f"✅ Translation sent successfully to {update.effective_user.id}")
        except Exception as e:
            logger.error(f"❌ Send Translation Error: {e}")
            # Fallback to plain text if HTML fails
            await update.message.reply_text(f"🌍 Tarjima ({lang_pair.upper()}):\n\n{translated_text}")
    else:
        # If in transcription mode but sent text, just echo or ignore
        await update.message.reply_text("💡 Menga ovozli xabar yuboring yoki Menyu orqali bo'limni tanlang.")
