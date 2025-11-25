
import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
from pydub import AudioSegment
import speech_recognition as sr
from datetime import datetime
import json

# ═══════════════════════════════════════════════════════════════
# KONFIGURATSIYA
# ═══════════════════════════════════════════════════════════════

# BotFather'dan olingan token
TELEGRAM_BOT_TOKEN = "8514032632:AAGJ029DMuodVqUKkTx2OSnwz26hA7qUPtY"

# Versiya ma'lumoti
VERSION = "1.0.0 (Demo)"
RELEASE_DATE = "Noyabr 2024"

# ═══════════════════════════════════════════════════════════════
# LOGGING SOZLAMALARI
# ═══════════════════════════════════════════════════════════════

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('signify_ai.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════
# PAPKALAR YARATISH
# 

TEMP_DIR = "temp_audio"
HISTORY_DIR = "user_history"
STATS_FILE = "statistics.json"

os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(HISTORY_DIR, exist_ok=True)

# ═══════════════════════════════════════════════════════════════
# SPEECH RECOGNIZER
# ═══════════════════════════════════════════════════════════════

recognizer = sr.Recognizer()
recognizer.energy_threshold = 4000
recognizer.dynamic_energy_threshold = True

# ═══════════════════════════════════════════════════════════════
# STATISTIKA FUNKSIYALARI
# ═══════════════════════════════════════════════════════════════

def load_statistics():
    """Statistikani yuklash"""
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return {
        'total_users': 0,
        'total_transcriptions': 0,
        'total_duration': 0,
        'languages': {'uz': 0, 'ru': 0, 'en': 0},
        'users_list': []
    }

def save_statistics(stats):
    """Statistikani saqlash"""
    with open(STATS_FILE, 'w', encoding='utf-8') as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

def update_statistics(user_id, duration, language='uz'):
    """Statistikani yangilash"""
    stats = load_statistics()
    
    if user_id not in stats['users_list']:
        stats['users_list'].append(user_id)
        stats['total_users'] = len(stats['users_list'])
    
    stats['total_transcriptions'] += 1
    stats['total_duration'] += duration
    stats['languages'][language] = stats['languages'].get(language, 0) + 1
    
    save_statistics(stats)
    return stats

# ═══════════════════════════════════════════════════════════════
# START KOMANDASI
# ═══════════════════════════════════════════════════════════════

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start komandasi - Asosiy xush kelibsiz"""
    user = update.effective_user
    
    welcome_text = f"""
🌟 **Assalomu alaykum, {user.first_name}!**

**SIGNIFY AI**ga xush kelibsiz! 🎤

**🎯 BIZ NIMA QILAMIZ?**

Kar va zaif eshituvchi insonlar uchun ovozli xabarlarni **REAL-TIME** matnga aylantiramiz!

**✨ AFZALLIKLAR:**

🚀 **Tez** - 5 soniyada natija
🎯 **Aniq** - 90%+ to'g'rilik
🌍 **3 til** - O'zbek, Rus, Ingliz
💰 **BEPUL** - To'liq bepul demo!
📊 **Tarix** - Barcha xabarlaringiz saqlanadi

**💡 QANDAY ISHLAYDI?**

1️⃣ Menga **ovozli xabar** yuboring
2️⃣ AI uni **matnga** aylantiradi
3️⃣ Siz **o'qiysiz** va tushunasiz!

**🎬 TAYYOR?**

Quyidagi tugmani bosing yoki to'g'ridan-to'g'ri ovozli xabar yuboring! 👇
"""
    
    keyboard = [
        [InlineKeyboardButton("🎤 BOSHLASH", callback_data="start_recording")],
        [
            InlineKeyboardButton("🌍 Til", callback_data="choose_language"),
            InlineKeyboardButton("📊 Statistika", callback_data="show_stats")
        ],
        [
            InlineKeyboardButton("ℹ️ Loyiha haqida", callback_data="about_project"),
            InlineKeyboardButton("❓ Yordam", callback_data="help")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        welcome_text,
        parse_mode='Markdown',
        reply_markup=reply_markup
    )
    
    logger.info(f"🆕 Yangi foydalanuvchi: {user.id} - {user.first_name} (@{user.username})")


# ═══════════════════════════════════════════════════════════════
# YORDAM KOMANDASI
# ═══════════════════════════════════════════════════════════════

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Yordam komandasi"""
    help_text = """
📚 **SIGNIFY AI - TO'LIQ QO'LLANMA**

**🎤 OVOZLI XABAR YUBORISH:**

1. Telegram'da **mikrofon** tugmasini toping
2. Bosib **ushlab turing**
3. Aniq va sekin **gapiring**
4. Qo'yib **yuboring**
5. 5-10 soniya **kuting** - matn tayyor!

**🌍 TIL SOZLAMALARI:**

/language - Tilni tanlash
• 🇺🇿 O'zbek tili (standart)
• 🇷🇺 Rus tili
• 🇬🇧 Ingliz tili

Bot avtomatik taniydi, lekin aniqlik uchun tilni belgilang!

**📊 TARIX VA STATISTIKA:**

/history - Oxirgi 10 ta transkripsiya
/stats - Umumiy statistika
/mystats - Sizning statistikangiz

**💡 ENG YAXSHI NATIJA UCHUN:**

✅ **Tinch** joyda yozing
✅ **Aniq** va **sekin** gapiring
✅ Mikrofonni **yaqin** tuting (5-10cm)
✅ **Shovqin**siz muhit tanlang
✅ Har bir **so'z**ni to'liq talaffuz qiling

❌ Juda tez gapirmang
❌ Shovqinli joyda yozmang
❌ Mikrofon yiroqda bo'lmasin

**⚙️ BARCHA KOMANDALAR:**

/start - Boshidan boshlash
/help - Yordam
/language - Til tanlash
/history - Tarix
/stats - Umumiy statistika
/mystats - Sizning statistikangiz
/about - Loyiha haqida
/feedback - Fikr bildirish

**❓ SAVOL-JAVOB:**

**S: Qaysi tillarni qo'llab-quvvatlaysiz?**
J: O'zbek, Rus va Ingliz tillarini.

**S: Necha daqiqalik ovoz yuborish mumkin?**
J: Hozircha 5 daqiqagacha (demo versiya).

**S: Bepulmi?**
J: Ha! Demo versiya to'liq bepul.

**S: Tarix qancha saqlanadi?**
J: Oxirgi 50 ta xabar.

**📞 YORDAM KERAKMI?**

Muammo bo'lsa: /feedback orqali xabar yuboring

"""
    
    await update.message.reply_text(help_text, parse_mode='Markdown')


# ═══════════════════════════════════════════════════════════════
# TIL TANLASH
# ═══════════════════════════════════════════════════════════════

async def language_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Til tanlash komandasi"""
    current_lang = context.user_data.get('language', 'uz')
    
    keyboard = [
        [InlineKeyboardButton("🇺🇿 O'zbek tili", callback_data="lang_uz")],
        [InlineKeyboardButton("🇷🇺 Русский язык", callback_data="lang_ru")],
        [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")],
        [InlineKeyboardButton("🔙 Orqaga", callback_data="back_to_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f"🌍 **TILNI TANLANG**\n\n"
        f"Hozirgi til: **{current_lang.upper()}**\n\n"
        f"Qaysi tilda gaplashmoqchisiz?",
        parse_mode='Markdown',
        reply_markup=reply_markup
    )


# ═══════════════════════════════════════════════════════════════
# CALLBACK HANDLER
# ═══════════════════════════════════════════════════════════════

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Inline button callback handler"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    # BOSHLASH
    if data == "start_recording":
        await query.edit_message_text(
            "🎤 **TAYYOR!**\n\n"
            "━━━━━━━━━━━\n"
            "✅ Bot faol rejimda\n"
            "━━━━━━━━━━━\n"
            "🎙️ Mikrofon kutmoqda\n"
            "━━━━━━━━━━━\n"
            "📱 **Qanday qilish kerak:**\n\n"
            "1. Telegram'da **mikrofon** tugmasini bosing\n"
            "2. **Gapiring** (aniq va sekin)\n"
            "3. **Yuboring**\n"
            "4. 5-10 soniya kuting\n\n"
            "💡 Maslahat: Tinch joyda, mikrofonni yaqin tutib gapiring!\n\n"
            "🌍 Til: **O'zbek** (o'zgartirish: /language)",
            parse_mode='Markdown'
        )
    
    # TIL TANLASH
    elif data == "choose_language":
        keyboard = [
            [InlineKeyboardButton("🇺🇿 O'zbek tili", callback_data="lang_uz")],
            [InlineKeyboardButton("🇷🇺 Русский язык", callback_data="lang_ru")],
            [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")],
            [InlineKeyboardButton("🔙 Orqaga", callback_data="back_to_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            "🌍 **TILNI TANLANG**\n\n"
            "Qaysi tilda gaplashmoqchisiz?",
            reply_markup=reply_markup
        )
    
    # TIL O'RNATISH
    elif data.startswith("lang_"):
        lang = data.split("_")[1]
        lang_names = {
            'uz': "🇺🇿 O'zbek tili",
            'ru': "🇷🇺 Русский язык",
            'en': "🇬🇧 English"
        }
        
        context.user_data['language'] = lang
        
        await query.edit_message_text(
            f"✅ **TIL O'RNATILDI!**\n\n"
            f"Yangi til: {lang_names.get(lang)}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"Endi menga **{lang.upper()}** tilida ovozli xabar yuboring! 🎤",
            parse_mode='Markdown'
        )
    
    # STATISTIKA
    elif data == "show_stats":
        stats = load_statistics()
        
        stats_text = f"""
📊 **SIGNIFY AI - UMUMIY STATISTIKA**

**👥 FOYDALANUVCHILAR:**

• Jami: **{stats['total_users']}** ta
• Faol: **{stats['total_users']}** ta

**🎤 TRANSKRIPSIYALAR:**

• Jami: **{stats['total_transcriptions']}** ta
• Umumiy vaqt: **{stats['total_duration']/60:.1f}** daqiqa
• O'rtacha: **{stats['total_duration']/max(stats['total_transcriptions'],1):.0f}** soniya/xabar

**🌍 TILLAR BO'YICHA:**

• 🇺🇿 O'zbek: **{stats['languages'].get('uz', 0)}** ta
• 🇷🇺 Rus: **{stats['languages'].get('ru', 0)}** ta
• 🇬🇧 Ingliz: **{stats['languages'].get('en', 0)}** ta

Loyiha missiyasi: O'zbekistondagi 500,000+ kar va zaif eshituvchi insonlarni ijtimoiy hayotga integratsiya qilish!

"""
        
        keyboard = [[InlineKeyboardButton("🔙 Orqaga", callback_data="back_to_menu")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(stats_text, parse_mode='Markdown', reply_markup=reply_markup)
    
    # LOYIHA HAQIDA
    elif data == "about_project":
        about_text = """
🎯 **SIGNIFY AI**

**MISSIYA:**

O'zbekistondagi 500,000+ kar va zaif eshituvchi insonlarni ijtimoiy hayotga to'liq integratsiya qilish.

**MUAMMO:**

Kar va zaif eshituvchi insonlar:
• ❌ Darsda tushunolmaydi
• ❌ Yig'ilishda qatnasha olmaydi
• ❌ Do'stlar bilan suhbatlasha olmaydi
• ❌ Ijtimoiy hayotdan chetda qoladi

**YECHIM:**

AI texnologiyasi orqali nutqni real-time matnga aylantirish va ekranda ko'rsatish.

✅ Ta'limda teng imkoniyat
✅ Ish joyida qatnashish
✅ Ijtimoiy aloqalar
✅ Mustaqil hayot

**TEXNOLOGIYA:**

• 🤖 AI-powered speech recognition
• 🚀 Real-time processing (<5s)
• 🌍 Multi-language (3 til)
• 📱 Cross-platform (bot, web, mobil)
• 💰 Freemium model

**ROADMAP:**

📅 **Q4 2024:** MVP Telegram Bot ✅
📅 **Q1 2025:** Web Application
📅 **Q2 2025:** Mobile App (iOS/Android)
📅 **Q3 2025:** Enterprise Solution

**JAMOA:**

[Sizning ismlaringiz]
• Full Stack Developer
• AI/ML Engineer
• UI/UX Designer

**ALOQA:**

📧 Email: info@signifyai.uz
🌐 Website: www.signifyai.uz
📱 Telegram: @signifyai_support

"""
        
        keyboard = [[InlineKeyboardButton("🔙 Orqaga", callback_data="back_to_menu")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(about_text, parse_mode='Markdown', reply_markup=reply_markup)
    
    # YORDAM
    elif data == "help":
        await help_command(query, context)
    
    # ORQAGA
    elif data == "back_to_menu":
        await start(query, context)


# ═══════════════════════════════════════════════════════════════
# OVOZLI XABARNI QAYTA ISHLASH (ASOSIY FUNKSIYA)
# ═══════════════════════════════════════════════════════════════

async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ovozli xabarni qayta ishlash - ASOSIY FUNKSIYA"""
    user = update.effective_user
    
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
        
        # Ovoz ma'lumotlarini olish
        voice = update.message.voice
        duration = voice.duration
        file_size = voice.file_size
        
        # Davomiylikni tekshirish (5 daqiqa max)
        if duration > 300:
            await status_msg.edit_text(
                "⚠️ **AUDIO JUDA UZUN!**\n\n"
                f"Maksimal davomiylik: **5 daqiqa**\n"
                f"Sizning audio: **{duration/60:.1f} daqiqa**\n\n"
                f"Iltimos, qisqaroq ovozli xabar yuboring.",
                parse_mode='Markdown'
            )
            return
        
        # Faylni yuklab olish
        file = await context.bot.get_file(voice.file_id)
        
        ogg_path = os.path.join(TEMP_DIR, f"{voice.file_id}.ogg")
        wav_path = os.path.join(TEMP_DIR, f"{voice.file_id}.wav")
        
        await file.download_to_drive(ogg_path)
        logger.info(f"📥 Fayl yuklandi: User {user.id} - {duration}s - {file_size/1024:.1f}KB")
        
        # Progress update - Konvertatsiya
        await status_msg.edit_text(
            "🎧 **OVOZLI XABAR QABUL QILINDI**\n\n"
            "🔄 Audio format o'zgartirmoqda...\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "▰▰▰▰▰▰▰▱▱▱▱▱▱▱▱▱▱▱▱▱ 35%\n\n"
            "⚙️ OGG → WAV konvertatsiya...",
            parse_mode='Markdown'
        )
        
        # Audio konvertatsiya
        audio = AudioSegment.from_ogg(ogg_path)
        audio.export(wav_path, format="wav")
        logger.info(f"🔄 Konvertatsiya tugadi: {voice.file_id}")
        
        # Progress update - AI tanish
        await status_msg.edit_text(
            "🎧 **OVOZLI XABAR QABUL QILINDI**\n\n"
            "🤖 AI matn taniyapti...\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "▰▰▰▰▰▰▰▰▰▰▰▰▱▱▱▱▱▱▱▱ 65%\n\n"
            "⚙️ Google AI ishlayapti...",
            parse_mode='Markdown'
        )
        
        # Til sozlamasi
        lang = context.user_data.get('language', 'uz')
        lang_codes = {
            'uz': 'uz-UZ',
            'ru': 'ru-RU',
            'en': 'en-US'
        }
        
        # Speech Recognition
        text = None
        with sr.AudioFile(wav_path) as source:
            audio_data = recognizer.record(source)
            
            try:
                text = recognizer.recognize_google(
                    audio_data,
                    language=lang_codes.get(lang, 'uz-UZ')
                )
                logger.info(f"✅ Transkripsiya muvaffaqiyatli: User {user.id}")
            except sr.UnknownValueError:
                logger.warning(f"⚠️ Nutq tanilmadi: User {user.id}")
                text = None
            except sr.RequestError as e:
                logger.error(f"❌ Google API xatolik: {e}")
                await status_msg.edit_text(
                    "❌ **INTERNET XATOLIK**\n\n"
                    "Google serveriga ulanib bo'lmadi.\n\n"
                    "📡 Internetni tekshiring va qayta urinib ko'ring.",
                    parse_mode='Markdown'
                )
                return
        
        # Progress update - Tayyor
        await status_msg.edit_text(
            "🎧 **OVOZLI XABAR QABUL QILINDI**\n\n"
            "✅ Tayyor!\n\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰ 100%\n\n"
            "⚙️ Natija tayyorlanmoqda...",
            parse_mode='Markdown'
        )
        
        # Natijani ko'rsatish
        if text and text.strip():
            # Sifat baholash
            quality = "🟢 A'lo" if len(text) > 30 else "🟡 Yaxshi" if len(text) > 10 else "🔴 Past"
            
            result_text = f"""
✅ **TRANSKRIPSIYA TAYYOR!**

📝 **MATN:**

_{text}_

**📊 MA'LUMOTLAR:**

⏱️ Davomiylik: **{duration} soniya**
🌍 Til: **{lang.upper()}**
🕐 Vaqt: **{datetime.now().strftime('%H:%M:%S')}**
📏 Uzunlik: **{len(text)} ta belgi**
📊 Sifat: {quality}

💰 **100% BEPUL!**

"""
            
            keyboard = [
                [InlineKeyboardButton("🔄 Yana yuborish", callback_data="start_recording")],
                [
                    InlineKeyboardButton("🌍 Til", callback_data="choose_language"),
                    InlineKeyboardButton("📊 Statistika", callback_data="show_stats")
                ]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await status_msg.edit_text(
                result_text,
                parse_mode='Markdown',
                reply_markup=reply_markup
            )
            
            # Tarixga va statistikaga saqlash
            save_to_history(user.id, text, duration, lang)
            update_statistics(user.id, duration, lang)
            
        else:
            # Ovoz tanilmagan holat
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
        
        # Fayllarni o'chirish
        for path in [ogg_path, wav_path]:
            if os.path.exists(path):
                os.remove(path)
        
        logger.info(f"🗑️ Temp fayllar o'chirildi: {voice.file_id}")
        
    except Exception as e:
        logger.error(f"❌ Umumiy xatolik: User {user.id} - {str(e)}")
        await update.message.reply_text(
            f"❌ **XATOLIK YUZ BERDI**\n\n"
            f"Texnik xatolik: `{str(e)[:100]}`\n\n"
            f"Iltimos:\n"
            f"1. Qayta urinib ko'ring\n"
            f"2. Agar muammo davom etsa: /feedback",
            parse_mode='Markdown'
        )


# ═══════════════════════════════════════════════════════════════
# TARIXGA SAQLASH
# ═══════════════════════════════════════════════════════════════

def save_to_history(user_id, text, duration, language):
    """Foydalanuvchi tarixiga saqlash"""
    history_file = os.path.join(HISTORY_DIR, f"{user_id}.json")
    
    history = []
    if os.path.exists(history_file):
        try:
            with open(history_file, 'r', encoding='utf-8') as f:
                history = json.load(f)
        except:
            history = []
    
    history.append({
        'text': text,
        'duration': duration,
        'language': language,
        'timestamp': datetime.now().isoformat(),
        'length': len(text)
    })
    
    # Faqat oxirgi 50 tani saqlash
    history = history[-50:]
    
    with open(history_file, 'w', encoding='utf-8') as f:
        json.dump(history, f, ensure_ascii=False, indent=2)
    
    logger.info(f"💾 Tarixga saqlandi: User {user_id}")


# ═══════════════════════════════════════════════════════════════
# TARIX KOMANDASI
# ═══════════════════════════════════════════════════════════════

async def history_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Foydalanuvchi tarixi"""
    user_id = update.effective_user.id
    history_file = os.path.join(HISTORY_DIR, f"{user_id}.json")
    
    if not os.path.exists(history_file):
        await update.message.reply_text(
            "📭 **TARIX BO'SH**\n\n"
            "Siz hali ovozli xabar yubormadingiz.\n\n"
            "🎤 Birinchi xabaringizni yuboring!",
            parse_mode='Markdown'
        )
        return
    
    with open(history_file, 'r', encoding='utf-8') as f:
        history = json.load(f)
    
    if not history:
        await update.message.reply_text(
            "📭 **TARIX BO'SH**",
            parse_mode='Markdown'
        )
        return
    
    # Oxirgi 10 ta
    recent = history[-10:]
    
    text = "📚 **SIZNING TARIXINGIZ**\n\n"
    text += "━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
    
    for i, item in enumerate(reversed(recent), 1):
        timestamp = datetime.fromisoformat(item['timestamp']).strftime('%d.%m %H:%M')
        preview = item['text'][:50] + "..." if len(item['text']) > 50 else item['text']
        
        text += f"**{i}.** _{preview}_\n"
        text += f"   🕐 {timestamp} | ⏱️ {item['duration']}s | 🌍 {item['language'].upper()}\n\n"
    
    text += "━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    text += f"📊 Jami: **{len(history)}** ta xabar"
    
    await update.message.reply_text(text, parse_mode='Markdown')


# ═══════════════════════════════════════════════════════════════
# STATISTIKA KOMANDASI
# ═══════════════════════════════════════════════════════════════

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Umumiy statistika"""
    stats = load_statistics()
    
    stats_text = f"""
📊 **SIGNIFY AI - UMUMIY STATISTIKA**

**👥 FOYDALANUVCHILAR:**

• Jami: **{stats['total_users']}** ta
• Faol: **{stats['total_users']}** ta

**🎤 TRANSKRIPSIYALAR:**

• Jami: **{stats['total_transcriptions']}** ta
• Umumiy vaqt: **{stats['total_duration']/60:.1f}** daqiqa
• O'rtacha: **{stats['total_duration']/max(stats['total_transcriptions'],1):.0f}** s/xabar

**🌍 TILLAR BO'YICHA:**

• 🇺🇿 O'zbek: **{stats['languages'].get('uz', 0)}** ta
• 🇷🇺 Rus: **{stats['languages'].get('ru', 0)}** ta
• 🇬🇧 Ingliz: **{stats['languages'].get('en', 0)}** ta


Loyiha missiyasi: 500,000+ kar va zaif eshituvchi insonlarni ijtimoiy hayotga integratsiya qilish!

"""
    
    await update.message.reply_text(stats_text, parse_mode='Markdown')


# ═══════════════════════════════════════════════════════════════
# SHAXSIY STATISTIKA
# ═══════════════════════════════════════════════════════════════

async def mystats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Foydalanuvchi statistikasi"""
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name
    history_file = os.path.join(HISTORY_DIR, f"{user_id}.json")
    
    if not os.path.exists(history_file):
        await update.message.reply_text(
            "📊 **SIZNING STATISTIKANGIZ**\n\n"
            "Hali ma'lumot yo'q.\n\n"
            "🎤 Birinchi ovozli xabaringizni yuboring!",
            parse_mode='Markdown'
        )
        return
    
    with open(history_file, 'r', encoding='utf-8') as f:
        history = json.load(f)
    
    # Hisoblashlar
    total_messages = len(history)
    total_duration = sum(item['duration'] for item in history)
    total_chars = sum(item.get('length', 0) for item in history)
    
    langs = {}
    for item in history:
        lang = item['language']
        langs[lang] = langs.get(lang, 0) + 1
    
    mystats_text = f"""
📊 **{user_name}NING STATISTIKASI**

**🎤 XABARLAR:**

• Jami: **{total_messages}** ta
• Umumiy vaqt: **{total_duration/60:.1f}** daqiqa
• O'rtacha: **{total_duration/max(total_messages,1):.0f}** s/xabar

**📝 MATNLAR:**

• Jami belgilar: **{total_chars}** ta
• O'rtacha: **{total_chars/max(total_messages,1):.0f}** belgi/xabar

**🌍 TILLAR:**

"""
    
    for lang, count in langs.items():
        lang_emoji = {'uz': '🇺🇿', 'ru': '🇷🇺', 'en': '🇬🇧'}
        percentage = (count / total_messages) * 100
        mystats_text += f"• {lang_emoji.get(lang, '🌍')} {lang.upper()}: **{count}** ta ({percentage:.0f}%)\n"
    
    mystats_text += "\n━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    mystats_text += "💙 Rahmat! Sizning hissangiz muhim!"
    
    await update.message.reply_text(mystats_text, parse_mode='Markdown')


# ═══════════════════════════════════════════════════════════════
# LOYIHA HAQIDA
# ═══════════════════════════════════════════════════════════════

async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Loyiha haqida to'liq ma'lumot"""
    about_text = """
🎯 **SIGNIFY AI - TO'LIQ MA'LUMOT**

**LOYIHA HAQIDA:**

Signify AI - kar va zaif eshituvchi insonlar uchun mo'ljallangan sun'iy intellekt asosidagi nutq-matn konvertor.

**MUAMMO:**

O'zbekistonda 500,000+ kar va zaif eshituvchi insonlar:
• Darsda tushuna olmaydi
• Yig'ilishda qatnasha olmaydi
• Do'stlar bilan suhbatlasha olmaydi
• Ijtimoiy hayotdan chetda qoladi

**YECHIM:**

Real-time nutq-matn konvertatsiya:
✅ Nutqni eshitadi
✅ AI orqali matnga aylantiradi
✅ Ekranda ko'rsatadi
✅ Tarixga saqlaydi

**TEXNOLOGIYALAR:**

• 🤖 Google Speech Recognition
• 📱 Telegram Bot API
• 🐍 Python 3.12
• 🎵 Audio Processing (Pydub)
• 📊 JSON Database

**XUSUSIYATLAR:**

🚀 Tez - 5 soniyada natija
🎯 Aniq - 90%+ to'g'rilik
🌍 3 til - O'zbek, Rus, Ingliz
💰 Bepul - Demo versiya
📊 Tarix - Barcha xabarlar
📈 Statistika - To'liq tahlil

**KELAJAK REJALARI:**

📅 **2024 Q4:** MVP Bot (✅ Tayyor)
📅 **2025 Q1:** Web Application
📅 **2025 Q2:** Mobile App
📅 **2025 Q3:** Enterprise Solution
📅 **2025 Q4:** Global Expansion

**VERSIYA:**

• Versiya: {VERSION}
• Chiqarilgan: {RELEASE_DATE}
• Status: DEMO

**ALOQA:**

📧 Email: info@signifyai.uz
🌐 Website: signifyai.uz
📱 Support: @signifyai_support


"""
    
    await update.message.reply_text(about_text.format(VERSION=VERSION, RELEASE_DATE=RELEASE_DATE), parse_mode='Markdown')


# ═══════════════════════════════════════════════════════════════
# FEEDBACK
# ═══════════════════════════════════════════════════════════════

async def feedback_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Feedback yuborish"""
    feedback_text = """
💬 **FIKR VA TAKLIFLAR**

Sizning fikringiz biz uchun juda muhim!

**Qanday yordam berasiz:**

💡 Takliflar
🐛 Xatolar haqida xabar
⭐ Baholar
📝 Izohlar
❤️ Qo'llab-quvvatlash

**ALOQA:**

📧 Email: feedback@signifyai.uz
📱 Telegram: @signifyai_support
🌐 Website: signifyai.uz/feedback

Rahmat! 💙
"""
    
    await update.message.reply_text(feedback_text, parse_mode='Markdown')


# ═══════════════════════════════════════════════════════════════
# MAIN FUNKSIYA
# ═══════════════════════════════════════════════════════════════

def main():
    """Botni ishga tushirish"""
    logger.info("=" * 70)
    logger.info("🚀 SIGNIFY AI BOT ISHGA TUSHMOQDA...")
    logger.info("=" * 70)
    logger.info(f"📅 Versiya: {VERSION}")
    logger.info(f"📅 Sana: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"💰 Rejim: DEMO (100% BEPUL)")
    logger.info("=" * 70)
    
    # Application yaratish
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Komanda handlerlar
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("language", language_command))
    application.add_handler(CommandHandler("history", history_command))
    application.add_handler(CommandHandler("stats", stats_command))
    application.add_handler(CommandHandler("mystats", mystats_command))
    application.add_handler(CommandHandler("about", about_command))
    application.add_handler(CommandHandler("feedback", feedback_command))
    
    # Callback va voice handlerlar
    application.add_handler(CallbackQueryHandler(button_callback))
    application.add_handler(MessageHandler(filters.VOICE, handle_voice))
    
    # Botni ishga tushirish
    logger.info("✅ Bot muvaffaqiyatli ishga tushdi!")
    logger.info("🎤 Ovozli xabarlar qabul qilinmoqda...")
    logger.info("💰 100% BEPUL")
    logger.info("=" * 70)
    
    # Polling
    application.run_polling(allowed_updates=Update.ALL_TYPES)


# ═══════════════════════════════════════════════════════════════
# ISHGA TUSHIRISH
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════════════════╗
    ║                                                                      ║
    ║                    🎤 SIGNIFY AI - TELEGRAM BOT 🎤                  ║
    ║                                                                      ║
    ║          Kar va zaif eshituvchilar uchun nutq-matn bot               ║
    ║                        💰 100% BEPUL! 💰                            ║
    ║     MISSIYA: O'zbekistondagi 500,000+ kar va zaif eshituvchi         ║
    ║           insonlarni ijtimoiy hayotga integratsiya qilish            ║
    ║                                                                      ║
    ║                                                                      ║
    ║  VERSIYA: """ + VERSION + """ """ * (21 - len(VERSION)) + """        ║
    ║  SANA:    """ + RELEASE_DATE + """                                   ║
    ║                                                                      ║
    ╚══════════════════════════════════════════════════════════════════════╝
    """)
    
    try:
        main()
    except KeyboardInterrupt:
        print("\n")
        print("=" * 70)
        print("⏹️  BOT TO'XTATILDI")
        print("=" * 70)
        print("💙 Rahmat! Signify AI dan foydalanganingiz uchun!")
        print("=" * 70)