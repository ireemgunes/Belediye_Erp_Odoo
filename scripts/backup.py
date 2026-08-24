import os
import subprocess
import datetime
import glob
import sys

BACKUP_DIR = os.getenv("BACKUP_DIR", "./backups")
RETENTION_DAYS = int(os.getenv("RETENTION_DAYS", "14"))
DB_NAME = os.getenv("ODOO_DB_NAME", "odoo_belediye")
DB_USER = os.getenv("POSTGRES_USER", "odoo")
CONTAINER_NAME = os.getenv("DB_CONTAINER", "odoo_db")

os.makedirs(BACKUP_DIR, exist_ok=True)
timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
backup_filename = f"{DB_NAME}_backup_{timestamp}.dump"
backup_filepath = os.path.join(BACKUP_DIR, backup_filename)

print(f"[{timestamp}] Yedek aliniyor: {DB_NAME} -> {backup_filepath}")

cmd = [
    "docker", "exec", CONTAINER_NAME,
    "pg_dump", "-U", DB_USER, "-d", DB_NAME, "-F", "c"
]

try:
    with open(backup_filepath, "wb") as f:
        subprocess.run(cmd, stdout=f, check=True)
    size_mb = os.path.getsize(backup_filepath) / (1024 * 1024)
    print(f"[{timestamp}] Yedek basariyla alindi! Boyut: {size_mb:.2f} MB")
except Exception as e:
    print(f"[{timestamp}] HATA: Yedek alinamadi -> {e}")
    sys.exit(1)

# Retention policy: delete backups older than RETENTION_DAYS
cutoff = datetime.datetime.now() - datetime.timedelta(days=RETENTION_DAYS)
for fpath in glob.glob(os.path.join(BACKUP_DIR, f"{DB_NAME}_backup_*.dump")):
    try:
        mtime = datetime.datetime.fromtimestamp(os.path.getmtime(fpath))
        if mtime < cutoff:
            os.remove(fpath)
            print(f"Eski yedek silindi: {fpath}")
    except Exception:
        pass
