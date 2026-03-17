"""Command Handlers Module"""

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from config import VERSION, RELEASE_DATE, SUPPORTED_LANGUAGES, DEFAULT_LANGUAGE
from services.stats_service import get_stats_service

logger = logging.getLogger(__name__)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command handler"""
    user = update.effective_user
    
    welcome_text = f"""
🌟 **Assalomu alaykum, {user.first_name}!**

**SIGNIFY AI**ga xush kelibsiz! 🎤

**🎯 BIZ NIMA QILAMIZ?**

Kar va zaif eshituvchi insonlar uchun ovozli xabarlarni **REAL-TIME** matnga aylantiramiz!

**✨ AFZALLIKLAR:**

🚀 **Juda Tez** - <2 soniyada natija (Groq)
🎯 **O'ta Aniq** - Whisper v3 modeli
🌍 **3 til** - O'zbek, Rus, Ingliz
💰 **100% BEPUL** - To'liq bepul!
📊 **Tarix** - Barcha xabarlaringiz saqlanadi

**💡 QANDAY ISHLAYDI?**

1️⃣ Menga **ovozli xabar** yuboring
2️⃣ AI (Groq + Whisper) uni **matnga** aylantiradi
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
    
    logger.info(f"🆕 New user: {user.id} - {user.first_name} (@{user.username})")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Help command handler"""
    help_text = """
📚 **SIGNIFY AI - TO'LIQ QO'LLANMA**

**🎤 OVOZLI XABAR YUBORISH:**

1. Telegram'da **mikrofon** tugmasini toping
2. Bosib **ushlab turing**
3. Aniq va sekin **gapiring**
4. Qo'yib **yuboring**
5. 2-3 soniya **kuting** - matn tayyor!

**🌍 TIL SOZLAMALARI:**

/language - Tilni tanlash
• 🇺🇿 O'zbek tili (standart)
• 🇷🇺 Rus tili
• 🇬🇧 Ingliz tili

**💡 ENG YAXSHI NATIJA UCHUN:**

✅ **Tinch** joyda yozing
✅ **Aniq** va **sekin** gapiring
✅ Mikrofonni **yaqin** tuting (5-10cm)
✅ **Shovqin**siz muhit tanlang

**⚙️ BARCHA KOMANDALAR:**

/start - Boshidan boshlash
/help - Yordam
/language - Til tanlash
/about - Loyiha haqida

**❓ SAVOL-JAVOB:**

**S: Qaysi tillarni qo'llab-quvvatlaysiz?**
J: O'zbek, Rus va Ingliz tillarini.

**S: Bepulmi?**
J: Ha! 100% bepul va open-source.

**S: Tarix qancha saqlanadi?**
J: Oxirgi 50 ta xabar.
"""
    
    await update.message.reply_text(help_text, parse_mode='Markdown')


async def language_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Language selection command"""
    current_lang = context.user_data.get('language', DEFAULT_LANGUAGE)
    
    keyboard = [
        [InlineKeyboardButton("🇺🇿 O'zbek tili", callback_data="lang_uz")],
        [InlineKeyboardButton("🇷🇺 Русский язык", callback_data="lang_ru")],
        [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f"🌍 **TILNI TANLANG**\n\n"
        f"Hozirgi til: **{current_lang.upper()}**\n\n"
        f"Qaysi tilda gaplashmoqchisiz?",
        parse_mode='Markdown',
        reply_markup=reply_markup
    )


async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """About project command"""
    about_text = f"""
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

• 🤖 Groq API (Whisper-large-v3)
• 📱 Telegram Bot API
• 🐍 Python 3.12
• 💾 JSON Database
• 🆓 100% Open-Source

**XUSUSIYATLAR:**

🚀 Tez - <2 soniyada natija
🎯 Aniq - 95%+ to'g'rilik
🌍 3 til - O'zbek, Rus, Ingliz
💰 Bepul - To'liq bepul!
📊 Tarix - Barcha xabarlar

**VERSIYA:**

• Versiya: {VERSION}
• Chiqarilgan: {RELEASE_DATE}
• Status: PROFESSIONAL

**ALOQA:**

📧 Email: info@signifyai.uz
🌐 GitHub: github.com/signifyai
"""
    
    await update.message.reply_text(about_text, parse_mode='Markdown')


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Statistics command"""
    stats_service = get_stats_service()
    stats = stats_service.load_statistics()
    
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

💙 Loyiha missiyasi: O'zbekistondagi 500,000+ kar va zaif eshituvchi insonlarni ijtimoiy hayotga integratsiya qilish!
"""
    
    await update.message.reply_text(stats_text, parse_mode='Markdown')


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button callbacks"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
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
            "4. 2-3 soniya kuting\n\n"
            "💡 Maslahat: Tinch joyda, mikrofonni yaqin tutib gapiring!",
            parse_mode='Markdown'
        )
    
    elif data == "choose_language":
        keyboard = [
            [InlineKeyboardButton("🇺🇿 O'zbek tili", callback_data="lang_uz")],
            [InlineKeyboardButton("🇷🇺 Русский язык", callback_data="lang_ru")],
            [InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            "🌍 **TILNI TANLANG**\n\n"
            "Qaysi tilda gaplashmoqchisiz?",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    elif data.startswith("lang_"):
        lang = data.split("_")[1]
        context.user_data['language'] = lang
        
        await query.edit_message_text(
            f"✅ **TIL O'RNATILDI!**\n\n"
            f"Yangi til: {SUPPORTED_LANGUAGES.get(lang)}\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"Endi menga **{lang.upper()}** tilida ovozli xabar yuboring! 🎤",
            parse_mode='Markdown'
        )
    
    elif data == "show_stats":
        await stats_command(query, context)
    
    elif data == "about_project":
        await about_command(query, context)
    
    elif data == "help":
        await help_command(query, context)
