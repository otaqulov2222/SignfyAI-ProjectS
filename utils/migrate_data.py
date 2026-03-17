import json
import os
import sys
from pathlib import Path
import logging

# Add project root to sys.path
sys.path.append(str(Path(__file__).parent.parent))

from database.db_manager import DatabaseManager

# Setup basic logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

STATS_FILE = "statistics.json"
HISTORY_DIR = "user_history"

def migrate():
    # Initialize DB (creates file and schema)
    db = DatabaseManager()
    conn = db._get_connection()
    cursor = conn.cursor()

    # 1. Migrate Users from statistics.json
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, 'r', encoding='utf-8') as f:
                stats = json.load(f)
                users_list = stats.get('users_list', [])
                for user_id in users_list:
                    cursor.execute("INSERT OR IGNORE INTO users (telegram_id, username) VALUES (?, ?)", (user_id, "Legacy User"))
            logger.info(f"✅ Migrated {len(users_list)} users from global stats")
        except Exception as e:
            logger.error(f"⚠️ Error migrating statistics.json: {e}")

    # 2. Migrate User History
    history_path = Path(HISTORY_DIR)
    if history_path.exists():
        migrated_count = 0
        for history_file in history_path.glob("*.json"):
            try:
                user_id = int(history_file.stem)
                with open(history_file, 'r', encoding='utf-8') as f:
                    history_data = json.load(f)
                    for entry in history_data:
                        text = entry.get('text', '')
                        duration = entry.get('duration', 0)
                        lang = entry.get('language', 'uz')
                        timestamp = entry.get('timestamp')
                        
                        cursor.execute(
                            "INSERT INTO transcriptions (user_id, text, duration, language, timestamp) VALUES (?, ?, ?, ?, ?)",
                            (user_id, text, duration, lang, timestamp)
                        )
                migrated_count += 1
            except Exception as e:
                logger.error(f"⚠️ Error migrating history for {history_file.name}: {e}")
        logger.info(f"✅ Migrated history files for {migrated_count} users")

    conn.commit()
    conn.close()
    logger.info("🎉 DATA MIGRATION COMPLETE!")

if __name__ == "__main__":
    migrate()
