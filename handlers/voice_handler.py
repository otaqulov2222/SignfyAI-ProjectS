"""Voice Handler Module"""

import logging
import os
from telegram import Update
from telegram.ext import ContextTypes
from pathlib import Path
# from pydub import AudioSegment  # Removed to reduce dependencies

from config import TEMP_DIR, MAX_AUDIO_DURATION, DEFAULT_LANGUAGE
from services import get_groq_service
from services.stats_service import get_stats_service

logger = logging.getLogger(__name__)


async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle voice message processing"""
    user = update.effective_user
    current_mode = context.user_data.get('mode', 'transcription')
    
    import handlers.translation_handler as th
    import handlers.sound_handler as sh
    import handlers.meeting_handler as mh
    
    # 🕵️ ROUTING LOGIC: Delegate to specialized handlers if needed
    if current_mode == 'sound_monitor':
        logger.info(f"🔊 Routing to Sound Monitor: User {user.id}")
        return await sh.handle_sound_monitoring(update, context)
    elif current_mode == 'meeting':
        logger.info(f"👥 Routing to Meeting Handler: User {user.id}")
        return await mh.handle_meeting_monitoring(update, context)
    
    groq_service = get_groq_service()
    stats_service = get_stats_service()
    
    try:
        # Progress message
        status_msg = await update.message.reply_text(
            "🎧 **OVOZLI XABAR QABUL QILINDI**\n\n"
            "⏳ Qayta ishlanmoqda...\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "▰▰▰▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱ 15%\n\n"
            "⚙️ Fayl yuklanmoqda...",
            parse_mode='Markdown'
        )
        
        # Get voice data
        voice = update.message.voice
        duration = voice.duration
        file_size = voice.file_size
        
        # Check duration
        if duration > MAX_AUDIO_DURATION:
            await status_msg.edit_text(
                "⚠️ **AUDIO JUDA UZUN!**\n\n"
                f"Maksimal davomiylik: **{MAX_AUDIO_DURATION//60} daqiqa**\n"
                f"Sizning audio: **{duration/60:.1f} daqiqa**\n\n"
                f"Iltimos, qisqaroq ovozli xabar yuboring.",
                parse_mode='Markdown'
            )
            return
        
        # Download file
        file = await context.bot.get_file(voice.file_id)
        ogg_path = Path(TEMP_DIR) / f"{voice.file_id}.ogg"
        wav_path = Path(TEMP_DIR) / f"{voice.file_id}.wav"
        
        await file.download_to_drive(ogg_path)
        logger.info(f"📥 File downloaded: User {user.id} - {duration}s - {file_size/1024:.1f}KB")
        
        # Progress update
        await status_msg.edit_text(
            "🎧 **OVOZLI XABAR QABUL QILINDI**\n\n"
            "🔄 Format o'zgartirilmoqda (WAV)...\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "▰▰▰▰▰▱▱▱▱▱▱▱▱▱▱▱ 30%\n\n"
            "⚡ Sifat yaxshilanmoqda...",
            parse_mode='Markdown'
        )
        
        # Convert OGG to WAV using advanced noise reduction filters
        try:
            import subprocess
            # afftdn: Adaptive noise reduction
            # highpass/lowpass: Focus on human voice (200-3000Hz)
            # loudnorm: Professional volume leveling
            process = subprocess.run(
                ['ffmpeg', '-i', str(ogg_path), 
                 '-af', 'afftdn,highpass=f=200,lowpass=f=3000,loudnorm=I=-16:TP=-1.5:LRA=11,adelay=500|500,apad=pad_dur=2,astats=metadata=1:reset=1', 
                 '-ar', '16000', '-ac', '1', '-c:a', 'pcm_s16le', '-y', str(wav_path)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=True,
                text=True
            )
            
            # 🔊 Silence Detection: If the audio is too quiet, it's a hallucination risk
            # We check the stderr for astats output if we want, but a simpler way is checking file energy or using 'silencedetect'
            # For now, let's use a simple duration/energy heuristic if Whisper returns garbage
            logger.info(f"🔄 Converted to High-Fidelity WAV: {wav_path}")
        except Exception as e:
            logger.error(f"❌ Conversion failed: {e}")
            # Fallback to OGG if conversion fails
            wav_path = ogg_path
        
        # Progress update
        await status_msg.edit_text(
            "🎧 **OVOZLI XABAR QABUL QILINDI**\n\n"
            "🚀 Groq AI (Whisper) ishlamoqda...\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "▰▰▰▰▰▰▰▰▰▰▰▰▱▱▱▱▱▱▱▱ 65%\n\n"
            "⚡ Juda tezkor tahlil...",
            parse_mode='Markdown'
        )
        
        # Get user language preference
        lang = context.user_data.get('language', DEFAULT_LANGUAGE)
        
        # Transcribe (send WAV file)
        text, success = await groq_service.transcribe(wav_path, lang)
        
        # Display result
        if success and text and len(text.strip()) > 1:
            # 🧠 Intelligence Layer: Correct the text
            corrected_text = await groq_service.correct_text(text, language=lang)
            
            if not corrected_text:
                await status_msg.edit_text("⚠️ **OVOZ TANILMADI**\n\nHech qanday ma'noli gap topilmadi. Iltimos, balandroq gapiring.", parse_mode='Markdown')
                return
            
            quality = "🟢 A'lo" if len(corrected_text) > 30 else "🟡 Yaxshi" if len(corrected_text) > 10 else "🔴 Past"
            
            result_text = f"""
✅ **TRANSKRIPSIYA TAYYOR!**

📝 **MATN:**

_{corrected_text}_

**📊 MA'LUMOTLAR:**

⏱️ Davomiylik: **{duration} soniya**
🌍 Til: **{lang.upper()}**
📏 Uzunlik: **{len(corrected_text)} ta belgi**
📊 Sifat: {quality}

💰 **100% BEPUL!**
"""
            
            from telegram import InlineKeyboardButton, InlineKeyboardMarkup
            keyboard = [[InlineKeyboardButton("📺 Imo-ishora (Video)", callback_data=f"sign_{len(corrected_text)}")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await status_msg.edit_text(result_text, reply_markup=reply_markup, parse_mode='Markdown')
            
            # Save to history and stats
            try:
                username = user.username or "No Username"
                stats_service.add_transcription(
                    user_id=user.id,
                    username=username,
                    duration=duration,
                    language=lang,
                    text=corrected_text
                )
            except Exception as e:
                logger.error(f"Stats Error: {e}")
            
        else:
            await status_msg.edit_text(
                "⚠️ **OVOZ TANILMADI**\n\n"
                "Iltimos, qayta urinib ko'ring:\n\n"
                "✅ **Tinchroq** joyda yozing\n"
                "✅ **Aniqroq** va **sekinroq** gapiring\n"
                "✅ Mikrofonni **yaqinroq** tuting\n"
                "✅ **Shovqin**ni kamaytiring\n"
                "✅ Har bir **so'z**ni to'liq ayting\n\n"
                "💡 **Maslahat:** Tinch xonada, mikrofonga 5-10cm masofada gapiring!",
                parse_mode='Markdown'
            )
        
        # Cleanup
        try:
            if ogg_path.exists():
                os.remove(ogg_path)
            if wav_path.exists() and wav_path != ogg_path:
                os.remove(wav_path)
            logger.info(f"🗑️ Temp files deleted: {voice.file_id}")
        except Exception as e:
            logger.error(f"⚠️ Cleanup error: {e}")
        
    except Exception as e:
        logger.error(f"❌ Error in voice handler: User {user.id} - {str(e)}")
        await update.message.reply_text(
            f"❌ **XATOLIK YUZ BERDI**\n\n"
            f"Texnik xatolik: `{str(e)[:100]}`\n\n"
            f"Iltimos:\n"
            f"1. Qayta urinib ko'ring\n"
            f"2. Agar muammo davom etsa: /feedback",
            parse_mode='Markdown'
        )
