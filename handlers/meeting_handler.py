"""Meeting Handler (Phase 3 Suhbat Expert)"""

import logging
from pathlib import Path
from telegram import Update
from telegram.ext import ContextTypes
from services.groq_service import get_groq_service
from services.stats_service import get_stats_service

logger = logging.getLogger(__name__)

async def handle_meeting_monitoring(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Process meeting audio with speaker diarization"""
    user = update.effective_user
    voice = update.message.voice
    
    from config import TEMP_DIR
    import os
    status_msg = await update.message.reply_text(
        "👥 **SUHBAT TAHLIL QILINMOQDA**\n\n"
        "🧠 Sun'iy intellekt speakerlarni ajratmoqda...\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "🔄 Transkripsiya...",
        parse_mode='Markdown'
    )

    try:
        # Download
        file = await context.bot.get_file(voice.file_id)
        ogg_path = Path(TEMP_DIR) / f"meeting_{voice.file_id}.ogg"
        wav_path = Path(TEMP_DIR) / f"meeting_{voice.file_id}.wav"
        await file.download_to_drive(ogg_path)
        
        # Convert
        import subprocess
        subprocess.run(
            ['ffmpeg', '-i', str(ogg_path), '-ar', '16000', '-ac', '1', '-y', str(wav_path)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True
        )

        groq = get_groq_service()
        # 1. High-Precision Transcription
        text, success = await groq.transcribe(wav_path, language='uz')
        
        if not success or not text:
            await status_msg.edit_text("⚠️ **OVOZ TANILMADI**\n\nHech qanday ma'noli suhbat topilmadi.")
            return

        await status_msg.edit_text(
            "👥 **SUHBAT TAHLIL QILINMOQDA**\n\n"
            "🧠 Sun'iy intellekt speakerlarni ajratmoqda...\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "✅ Transkripsiya yakunlandi.\n"
            "👥 Speakerlarni aniqlash...",
            parse_mode='Markdown'
        )

        # 2. AI Diarization (Speaker ID)
        diarized_text = await groq.diarize_text(text)
        
        # 3. Save to Stats
        stats = get_stats_service()
        stats.add_transcription(
            user_id=update.effective_user.id,
            username=update.effective_user.username or "Unknown",
            duration=0, # Duration logic is handled in voice_handler
            language='uz',
            text=f"[MEETING] {diarized_text}"
        )

        result_text = f"""
👥 **SUHBAT (MATN):**

{diarized_text}

━━━━━━━━━━━━━━━━━━━━
📊 **MA'LUMOTLAR:**
🔄 Rejim: `Suhbat Expert (Guruh)`
✅ Holat: `Yakunlandi`
"""
        await status_msg.edit_text(result_text, parse_mode='Markdown')

        # Cleanup
        if ogg_path.exists(): os.remove(ogg_path)
        if wav_path.exists(): os.remove(wav_path)

    except Exception as e:
        logger.error(f"❌ Meeting Processing Error: {e}")
        await status_msg.edit_text(f"❌ Suhbatni tahlil qilishda xatolik: {e}")
