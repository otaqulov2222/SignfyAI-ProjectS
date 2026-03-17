"""Sound Handler Module (Phase 2)"""

import logging
import os
import subprocess
from pathlib import Path
from telegram import Update
from telegram.ext import ContextTypes
from config import TEMP_DIR
from services import get_groq_service
from services.stats_service import get_stats_service

logger = logging.getLogger(__name__)

async def handle_sound_monitoring(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle environmental sound analysis"""
    user = update.effective_user
    voice = update.message.voice
    
    status_msg = await update.message.reply_text(
        "🔊 **TOVUSH TAHLILI BOSHLANDI**\n\n"
        "🔍 Atrofdagi tovushlarni o'rganyapman...\n\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "⏳ Tahlil ketmoqda...",
        parse_mode='Markdown'
    )
    
    try:
        # Download
        file = await context.bot.get_file(voice.file_id)
        ogg_path = Path(TEMP_DIR) / f"sound_{voice.file_id}.ogg"
        wav_path = Path(TEMP_DIR) / f"sound_{voice.file_id}.wav"
        await file.download_to_drive(ogg_path)
        
        # Convert to WAV
        subprocess.run(
            ['ffmpeg', '-i', str(ogg_path), '-ar', '16000', '-ac', '1', '-y', str(wav_path)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True
        )
        
        # 🧠 Groq-Acoustic Strategy (V1 Prototype)
        # We use Whisper with a special "Acoustic Event" prompt
        groq_service = get_groq_service()
        
        # Enhanced acoustic prompt for environmental sounds
        acoustic_prompt = "ENVIRONMENTAL SOUND ANALYSIS. Detect sounds like: Siren (🚨), Baby crying (👶), Door knock (✊), Alarm (⚠️), Car horn (🚗), or Speech (🗣️). Provide a description of the sound event."
        
        text, success = await groq_service.transcribe(wav_path, lang='en', prompt=acoustic_prompt)
        
        # Intelligence Layer: Classify the event
        if success:
            correction_prompt = """
            You are an Acoustic Intelligence System for the deaf. 
            Analyze this transcription for acoustic events: '{text}'
            Identify the primary sound event: Emergency, Baby Cry, Door Knock, Speech, or Unknown.
            Respond ONLY with a 1-line result: '[Emoji] [Event Name] (Description in Uzbek)'.
            Example: '🚨 Siren (Favqulodda xavf belgisi)'
            """
            result = await groq_service.correct_text(text, system_prompt=correction_prompt)
            
            await status_msg.edit_text(
                f"🔊 **ACOUSTIC MONITOR:**\n\n"
                f"📍 Aniqlangan: **{result}**\n\n"
                "💡 *Eslatma: Bu tizim test rejimida ishlamoqda.*",
                parse_mode='Markdown'
            )
        else:
            await status_msg.edit_text("❌ Tovushni tahlil qila olmadim.")
            
        # Cleanup
        os.remove(ogg_path)
        os.remove(wav_path)
        
    except Exception as e:
        logger.error(f"❌ Sound Monitor Error: {e}")
        await status_msg.edit_text(f"❌ Xatolik: {str(e)}")
