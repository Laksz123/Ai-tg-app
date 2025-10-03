import os
from datetime import datetime
from supabase import create_client
from dotenv import load_dotenv
import json

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
BACKUP_DIR = "./backups"

def backup_database():
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)

    client = create_client(SUPABASE_URL, SUPABASE_KEY)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = os.path.join(BACKUP_DIR, f"backup_{timestamp}.json")

    backup_data = {
        "timestamp": timestamp,
        "tables": {}
    }

    tables = ["users", "request_quotas", "request_history", "payments"]

    print(f"Начинаем резервное копирование...")

    for table in tables:
        try:
            result = client.table(table).select("*").execute()
            backup_data["tables"][table] = result.data
            print(f"✓ Таблица {table}: {len(result.data)} записей")
        except Exception as e:
            print(f"✗ Ошибка при копировании таблицы {table}: {str(e)}")

    with open(backup_file, 'w', encoding='utf-8') as f:
        json.dump(backup_data, f, ensure_ascii=False, indent=2)

    print(f"\n✓ Резервная копия создана: {backup_file}")

    cleanup_old_backups()

def cleanup_old_backups(keep_last=10):
    if not os.path.exists(BACKUP_DIR):
        return

    backups = sorted([
        f for f in os.listdir(BACKUP_DIR)
        if f.startswith("backup_") and f.endswith(".json")
    ])

    if len(backups) > keep_last:
        for backup in backups[:-keep_last]:
            os.remove(os.path.join(BACKUP_DIR, backup))
            print(f"Удален старый бэкап: {backup}")

if __name__ == "__main__":
    backup_database()
