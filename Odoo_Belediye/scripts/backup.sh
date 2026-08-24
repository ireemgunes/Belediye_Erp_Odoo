#!/bin/bash
# ==============================================================================
# ODOO & POSTGRESQL AUTOMATED BACKUP SCRIPT
# Otomatik Yedekleme, Sıkıştırma ve Rotasyon Scripti
# ==============================================================================

set -e

# Ayarlar
BACKUP_DIR="${BACKUP_DIR:-./backups}"
RETENTION_DAYS="${RETENTION_DAYS:-14}"
DATE=$(date +"%Y%m%d_%H%M%S")
DB_NAME="${POSTGRES_DB:-odoo_belediye}"
DB_USER="${POSTGRES_USER:-odoo}"
CONTAINER_NAME="${DB_CONTAINER:-odoo_db}"

mkdir -p "$BACKUP_DIR"

BACKUP_FILE="$BACKUP_DIR/${DB_NAME}_backup_${DATE}.sql.gz"

echo "[$DATE] Veritabanı yedeği alınıyor: $DB_NAME..."

# PostgreSQL Dump & Gzip
docker exec "$CONTAINER_NAME" pg_dump -U "$DB_USER" -d "$DB_NAME" -F c | gzip > "$BACKUP_FILE"

echo "[$DATE] Yedek başarıyla oluşturuldu: $BACKUP_FILE ($(du -h "$BACKUP_FILE" | cut -f1))"

# Eski yedekleri temizle (Retention rotation)
echo "[$DATE] $RETENTION_DAYS günden eski yedekler temizleniyor..."
find "$BACKUP_DIR" -type f -name "${DB_NAME}_backup_*.sql.gz" -mtime +"$RETENTION_DAYS" -exec rm -f {} \;

echo "[$DATE] Yedekleme işlemi tamamlandı."
