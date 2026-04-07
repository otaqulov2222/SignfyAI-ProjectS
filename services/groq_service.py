"""Groq STT Service Module"""

import logging
from groq import Groq
from pathlib import Path
from deep_translator import GoogleTranslator
from config.settings import GROQ_API_KEY, GROQ_MODEL, GROQ_PROMPTS, GROQ_TEMPERATURE, GROQ_CHAT_MODEL

# Configure logging
logger = logging.getLogger(__name__)


class GroqService:
    """Groq Speech-to-Text and Intelligence Service"""
    
    def __init__(self):
        """Initialize Groq client"""
        if "gsk_" not in GROQ_API_KEY:
            raise ValueError("Invalid Groq API Key")
        
        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = GROQ_MODEL
        self.chat_model = GROQ_CHAT_MODEL
        self.temperature = GROQ_TEMPERATURE
        # self.prompt = GROQ_PROMPT  # Removed: we use dynamic prompts now

    async def correct_text(self, text: str, language: str = 'uz', system_prompt: str = None) -> str:
        """
        Smart correction or classification of text using Llama 3
        """
        # Hallucination Guard: Stop here if text is a known Whisper garbage string
        if self._is_hallucination(text):
            logger.warning(f"🛑 Blocking hallucinated correction for: '{text}'")
            return ""

        try:
            if not text or len(text) < 2:
                return text

            if not system_prompt:
                system_prompts = {
                'uz': """Siz Professional Stenografsiz (nutqni yozuvga o'giruvchi). 
                    VAZIFANGIZ: Berilgan transkripsiyadagi faqat IMTO (spelling) va SHEVA xatolarini to'g'irlash.
                    
                    MUTLOQ QOIDALAR:
                    1. JAVOB BERMA: Agar matn SAVOL bo'lsa ham, unga aslo javob berma. Faqat o'sha savolning imlosini to'g'irla.
                    2. FAQAT TO'G'IRLASH: Matnga birorta ham o'zingizdan so'z, izoh, yoki salom-alik qo'shmang!
                    3. VERBATIM: Ma'noni va so'zlarni O'ZGARTIRMANG. Faqat 'qalaysz' -> 'qalay siz' kabi shevalarni to'g'irlang.
                    4. AGAR SHUBHA BO'LSA: Agar matnda nima deyilgani tushunarsiz bo'lsa, o'zgartirmasdan boricha qaytaring.
                    5. 'Hakimiyat', 'Siyosat' kabi o'zingizdan mavzu qo'shmang!
                    """,
                    'ru': "Ты эксперт русского языка. Исправляй только орфографию. НЕ ДОБАВЛЯЙ новые слова. Верни только текст.",
                    'en': "You are an English expert. Correct only spelling and capitalization. DO NOT add new words or expand context. Return only the verbatim text."
                }
                prompt = system_prompts.get(language, system_prompts['uz'])
            else:
                prompt = system_prompt

            completion = self.client.chat.completions.create(
                model=self.chat_model,
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": text}
                ],
                temperature=0.2,  # Slightly increased for better correction creativity
                max_tokens=1024
            )
            
            corrected_text = completion.choices[0].message.content.strip()
            logger.info(f"🧠 AI Correction: '{text}' -> '{corrected_text}'")
            return corrected_text

        except Exception as e:
            logger.error(f"❌ Correction failed: {e}")
            return text  # Return original text if correction fails
    
    async def generate_gloss(self, text: str, language: str = 'uz') -> str:
        """
        Convert text into Sign Language Glosses (Phase 2 T2S)
        Example: "Men ertaga bozorga boraman" -> "MEN ERTAGA BOZOR BORISH"
        """
        try:
            prompt = f"""
            You are a Sign Language Linguistics expert. 
            Convert the following text into Sign Language GLOSSES (simplified syntax).
            Rules: Use UPPERCASE. Remove suffixes/affixes. Keep only root meanings. 
            Maintain S-O-V or S-V-O order depending on natural sign flow.
            
            Text: "{text}"
            Return ONLY the glosses.
            """
            
            completion = self.client.chat.completions.create(
                model=self.chat_model,
                messages=[
                    {"role": "system", "content": "You are a professional Sign Language Glosser."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1
            )
            gloss = completion.choices[0].message.content.strip().upper()
            logger.info(f"📺 Glossing: '{text}' -> '{gloss}'")
            return gloss
        except Exception as e:
            logger.error(f"❌ Glossing failed: {e}")
            return text.upper()

    async def diarize_text(self, text: str, language: str = 'uz') -> str:
        """
        Analyze a transcript and add Speaker Labels (Phase 3 Speaker ID)
        """
        try:
            prompt = f"""
            You are an expert at dialogue analysis. Analyze the following transcript and add speaker labels (SPIKER 1, SPIKER 2, etc.).
            Rules:
            1. Detect turn-taking based on punctuation and context.
            2. Each speaker's turn should be on a NEW LINE starting with its label.
            3. Do NOT add extra words, only labels.
            4. If there's only one speaker, keep it as it is but add a label.
            
            Text: "{text}"
            Return ONLY the labeled transcript.
            """
            
            completion = self.client.chat.completions.create(
                model=self.chat_model,
                messages=[
                    {"role": "system", "content": "You are a professional dialogue diarizer."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1
            )
            diarized = completion.choices[0].message.content.strip()
            logger.info(f"👥 Diarization completed for {len(text)} chars")
            return diarized
        except Exception as e:
            logger.error(f"❌ Diarization failed: {e}")
            return text

    async def translate_text(self, text: str, source_lang: str, target_lang: str) -> str:
        """
        Translate text using AI-Powered Professional Engine (Llama 3)
        Optimized for Uzbek dialects, shorthand, and informal language.
        """
        try:
            # 🧠 AI Strategy: Use Llama 3 for deep linguistic understanding
            system_prompt = f"""
            You are a World-Class Linguistic Expert and Translator.
            YOUR GOAL: Translate the following text from {source_lang} to {target_lang}.
            
            SPECIAL FOCUS (Uzbek Dialects & Shorthand):
            - Understand internet shorthand: 'qalaysz' (qalay siz), 'nima qvos' (nima qilyapsiz), 'qattasz' (qayerdasiz), 'nmaga' (nimaga).
            - Understand dialect variations (Tashkent, Samarkand, Fergana, Khorezm).
            - Translation must be NATURAL and CONTEXTUAL, not word-for-word.
            - If text is a greeting, use a natural greeting in the target language.
            - If text is informal, keep the translation informal but accurate.
            
            OUTPUT RULES:
            1. Return ONLY the translated text.
            2. NO explanations, NO quotes, NO extra words.
            """
            
            completion = self.client.chat.completions.create(
                model=self.chat_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": text}
                ],
                temperature=0.1
            )
            translation = completion.choices[0].message.content.strip().strip('"')
            
            if not translation:
                raise ValueError("Empty translation from AI")

            logger.info(f"🧠 AI Translation ({source_lang}->{target_lang}): '{text}' -> '{translation}'")
            return translation

        except Exception as e:
            logger.error(f"❌ AI Translation failed: {e}. Falling back to Google...")
            # Fallback to Google Translate if AI fails
            try:
                src = 'auto' if source_lang == 'auto' else source_lang
                translator = GoogleTranslator(source=src, target=target_lang)
                return translator.translate(text)
            except Exception as e2:
                logger.error(f"❌ Google Fallback failed: {e2}")
                return "Tarjima xatoligi yuz berdi."

    async def transcribe(self, audio_path: Path, language: str = 'uz', prompt: str = None) -> tuple[str, bool]:
        """
        Transcribe audio file to text
        
        Args:
            audio_path: Path to audio file (OGG format)
            language: Language code (uz, ru, en)
            prompt: Optional custom prompt for transcription control
        
        Returns:
            tuple: (transcribed_text, success)
        """
        try:
            # Use custom prompt if provided, otherwise use language default
            if not prompt:
                prompt = GROQ_PROMPTS.get(language, GROQ_PROMPTS.get('uz'))
            
            with open(audio_path, "rb") as file:
                # Transcribe with defined prompt
                transcription = self.client.audio.transcriptions.create(
                    file=(audio_path.name, file.read()),
                    model=self.model,
                    language=language,
                    prompt=prompt,
                    temperature=self.temperature,
                    response_format="json"
                )
                
                text = transcription.text
                
                # Hallucination Guard
                if self._is_hallucination(text):
                    logger.warning(f"🛑 Hallucination detected: '{text}'")
                    return "", False

                if text and text.strip():
                    logger.info(f"🎤 Verbatim Transcription: '{text.strip()}'")
                    # ✅ Mission Critical: For deaf assistant, we return exactly what we heard
                    return text.strip(), True
                else:
                    logger.warning("⚠️ Empty transcription result")
                    return "", False
                    
        except Exception as e:
            logger.error(f"❌ Groq API error: {e}")
            return str(e), False

    def _is_hallucination(self, text: str) -> bool:
        """Detect known Whisper hallucination strings"""
        if not text:
            return False
            
        garbage_patterns = [
            "amara.org", "subtitle by", "transcribed by", 
            "thank you for watching", "yulduzlar", "static",
            "shunisi aniqki", "albatta", "mana shunday",
            "o'zbek tilida", "open translations", "jamoasi tomonidan",
            "unidentified", "hmm", "ugh", "background music",
            "you for", "watch it", "translated by", "open subtitles",
            "al-fatiha", "surah", "bismillah", "amen", "amin",
            "thanks for listening", "please share", "subscribe",
            "yangi videolar", "obuna bo'ling", "layk bosing", "xayr", 
            "salom do'stlar", "bu videoda", "ko'rishingiz mumkin"
        ]
        
        text_lower = text.lower()
        for pattern in garbage_patterns:
            if pattern in text_lower:
                return True
        
        # Hard-filter for very short silence hallucinations
        if len(text_lower) > 20 and text_lower.count(' ') < 2:
            # Single long string without spaces in silent audio is usually garbage
            return True
            
        return False


# Singleton instance
_groq_service = None


def get_groq_service() -> GroqService:
    """Get or create Groq service instance"""
    global _groq_service
    if _groq_service is None:
        _groq_service = GroqService()
    return _groq_service
