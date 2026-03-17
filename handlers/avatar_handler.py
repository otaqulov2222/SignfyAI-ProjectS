"""Avatar Handler (Phase 2 T2S)"""

import logging
from telegram import Update
from telegram.ext import ContextTypes
from services import get_groq_service

logger = logging.getLogger(__name__)

async def handle_avatar_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle T2S Avatar requests"""
    query = update.callback_query
    await query.answer()
    
    # We retrieve the text from the original message (it's in the '📝 MATN:' section)
    original_text = query.message.text
    try:
        # Extract everything between 'MATN:' and '📊 MA'LUMOTLAR'
        parts = original_text.split("📝 MATN:")
        if len(parts) > 1:
            clean_text = parts[1].split("📊 MA'LUMOTLAR")[0].strip()
        else:
            clean_text = original_text[:100]
    except:
        clean_text = "Noma'lum"

    await query.edit_message_reply_markup(reply_markup=None) # Remove button to prevent multiple clicks
    
    status_msg = await query.message.reply_text(
        "📺 **IMO-ISHORA GENERATSIYASI**\n\n"
        "⏳ Sun'iy intellekt animatsiya yaratmoqda...\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🔄 Glossing tahlili...",
        parse_mode='Markdown'
    )

    try:
        groq = get_groq_service()
        # 1. Semantic Glossing
        gloss = await groq.generate_gloss(clean_text)
        
        await status_msg.edit_text(
            f"📺 **IMO-ISHORA TRANSLYATSIYASI**\n\n"
            f"🧠 **Glosser:** `{gloss}`\n\n"
            "📽️ **3D AVATAR VIDEO:**\n"
            "[Videoni ko'rish (Prototype)](https://www.spreadthesign.com/uz.uz/search/?q=" + gloss.replace(" ", "+") + ")\n\n"
            "💡 *Eslatma: To'liq 3D renderlash keyingi bosqichda qo'shiladi.*",
            parse_mode='Markdown',
            disable_web_page_preview=False
        )
        
    except Exception as e:
        logger.error(f"❌ Avatar Error: {e}")
        await status_msg.edit_text(f"❌ Animatsiya yaratishda xatolik: {e}")
