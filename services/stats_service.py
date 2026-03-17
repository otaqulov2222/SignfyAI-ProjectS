"""Statistics and History Service (SQL Version)"""

import logging
from datetime import datetime
from database.db_manager import DatabaseManager
from config import MAX_HISTORY_ITEMS

logger = logging.getLogger(__name__)

class StatsService:
    """Statistics and History Management via SQL"""
    
    def __init__(self):
        self.db = DatabaseManager()
    
    def _ensure_user(self, user_id: int, username: str = None):
        """Ensure user exists in DB"""
        user = self.db.fetch_one("SELECT telegram_id FROM users WHERE telegram_id = ?", (user_id,))
        if not user:
            self.db.execute_query(
                "INSERT INTO users (telegram_id, username) VALUES (?, ?)",
                (user_id, username)
            )
        elif username:
            self.db.execute_query(
                "UPDATE users SET username = ? WHERE telegram_id = ?",
                (username, user_id)
            )

    def add_transcription(self, user_id: int, username: str, duration: int, language: str = 'uz', text: str = ""):
        """Record a new transcription (Encrypted)"""
        try:
            from services.security_service import get_security_service
            sec = get_security_service()
            encrypted_text = sec.encrypt(text)
            
            self._ensure_user(user_id, username)
            self.db.execute_query(
                "INSERT INTO transcriptions (user_id, text, duration, language) VALUES (?, ?, ?, ?)",
                (user_id, encrypted_text, duration, language)
            )
            logger.info(f"📊 Recorded encrypted transcription for {user_id}")
        except Exception as e:
            logger.error(f"❌ Failed to record transcription: {e}")

    def add_translation(self, user_id: int, source_text: str, target_text: str, source_lang: str, target_lang: str):
        """Record a new translation (Encrypted)"""
        try:
            from services.security_service import get_security_service
            sec = get_security_service()
            enc_source = sec.encrypt(source_text)
            enc_target = sec.encrypt(target_text)
            
            self._ensure_user(user_id)
            self.db.execute_query(
                "INSERT INTO translations (user_id, source_text, target_text, source_lang, target_lang) VALUES (?, ?, ?, ?, ?)",
                (user_id, enc_source, enc_target, source_lang, target_lang)
            )
            logger.info(f"🌍 Recorded encrypted translation for {user_id}")
        except Exception as e:
            logger.error(f"❌ Failed to record translation: {e}")

    def get_global_stats(self) -> dict:
        """Get aggregated global statistics"""
        total_users = self.db.fetch_one("SELECT COUNT(*) FROM users")[0]
        total_trans = self.db.fetch_one("SELECT COUNT(*) FROM transcriptions")[0]
        total_dur = self.db.fetch_one("SELECT SUM(duration) FROM transcriptions")[0] or 0
        
        # Language distribution
        langs_raw = self.db.fetch_all("SELECT language, COUNT(*) FROM transcriptions GROUP BY language")
        languages = {lang: count for lang, count in langs_raw}
        
        return {
            'total_users': total_users,
            'total_transcriptions': total_trans,
            'total_duration': total_dur,
            'languages': languages
        }

    def get_user_history(self, user_id: int, limit: int = 10) -> list:
        """Get combined history for a user (Decrypted)"""
        from services.security_service import get_security_service
        sec = get_security_service()
        
        rows = self.db.fetch_all(
            "SELECT text, duration, language, timestamp FROM transcriptions WHERE user_id = ? ORDER BY timestamp DESC LIMIT ?",
            (user_id, limit)
        )
        history = []
        for r in rows:
            history.append({
                'text': sec.decrypt(r[0]),
                'duration': r[1],
                'language': r[2],
                'timestamp': r[3]
            })
        return history

# Singleton instance
_stats_service = None

def get_stats_service() -> StatsService:
    global _stats_service
    if _stats_service is None:
        _stats_service = StatsService()
    return _stats_service
