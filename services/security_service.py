"""Security Service for Data Encryption"""

import logging
from cryptography.fernet import Fernet
from config import ENCRYPTION_KEY

logger = logging.getLogger(__name__)

class SecurityService:
    """Handles encryption and decryption of sensitive data"""
    
    def __init__(self):
        if not ENCRYPTION_KEY:
            logger.error("❌ ENCRYPTION_KEY not found in configuration!")
            self.cipher = None
        else:
            try:
                self.cipher = Fernet(ENCRYPTION_KEY.encode())
            except Exception as e:
                logger.error(f"❌ Failed to initialize SecurityService: {e}")
                self.cipher = None

    def encrypt(self, text: str) -> str:
        """Encrypt text string"""
        if not text or not self.cipher:
            return text
        try:
            return self.cipher.encrypt(text.encode()).decode()
        except Exception as e:
            logger.error(f"❌ Encryption failed: {e}")
            return text

    def decrypt(self, encrypted_text: str) -> str:
        """Decrypt encrypted string"""
        if not encrypted_text or not self.cipher:
            return encrypted_text
        try:
            return self.cipher.decrypt(encrypted_text.encode()).decode()
        except Exception as e:
            # If decryption fails, it might be unencrypted text (e.g. legacy data)
            logger.debug(f"⚠️ Decryption failed (might be legacy data): {e}")
            return encrypted_text

# Singleton instance
_security_service = None

def get_security_service() -> SecurityService:
    """Get security service instance"""
    global _security_service
    if _security_service is None:
        _security_service = SecurityService()
    return _security_service
