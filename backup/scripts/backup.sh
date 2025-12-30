#!/bin/bash

# ARCHER Backup Script
# Creates encrypted, timestamped backups of critical data

set -euo pipefail

# Configuration
BACKUP_DIR="/backup/storage"
DATA_DIR="/backup/data"
MODELS_DIR="/backup/models"
LOGS_DIR="/backup/logs"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_NAME="archer_backup_${TIMESTAMP}.tar.gz.enc"
LOG_FILE="/backup/scripts/backup.log"

# Ensure backup directory exists
mkdir -p "$BACKUP_DIR"
mkdir -p "$(dirname "$LOG_FILE")"

# Log function
log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

log "Starting ARCHER backup process..."

# Create temporary backup file
TEMP_BACKUP="/tmp/archer_backup_${TIMESTAMP}.tar.gz"

log "Creating backup archive..."
tar -czf "$TEMP_BACKUP" \
    -C "$DATA_DIR" . \
    -C "$MODELS_DIR" . \
    -C "$LOGS_DIR" . 2>>"$LOG_FILE" || {
    log "ERROR: Failed to create backup archive"
    exit 1
}

log "Backup archive created: $TEMP_BACKUP"

# Encrypt the backup
if [ -f "$TEMP_BACKUP" ]; then
    log "Encrypting backup..."
    openssl enc -aes-256-cbc -salt -in "$TEMP_BACKUP" -out "$BACKUP_DIR/$BACKUP_NAME" -pass pass:"$BACKUP_ENCRYPTION_KEY" 2>>"$LOG_FILE" || {
        log "ERROR: Failed to encrypt backup"
        exit 1
    }
    
    log "Backup encrypted: $BACKUP_NAME"
    
    # Clean up temporary file
    rm -f "$TEMP_BACKUP"
    log "Cleaned up temporary backup file"
else
    log "ERROR: Backup archive not found"
    exit 1
fi

# Rotate old backups (keep last 7)
log "Rotating old backups..."
ls -t "$BACKUP_DIR"/archer_backup_*.tar.gz.enc | tail -n +8 | xargs rm -f 2>/dev/null || true

# Verify backup integrity
log "Verifying backup integrity..."
openssl enc -d -aes-256-cbc -in "$BACKUP_DIR/$BACKUP_NAME" -pass pass:"$BACKUP_ENCRYPTION_KEY" | tar -tzf - >/dev/null 2>>"$LOG_FILE" || {
    log "ERROR: Backup verification failed"
    exit 1
}

log "Backup verification successful"

# Calculate backup size
BACKUP_SIZE=$(du -h "$BACKUP_DIR/$BACKUP_NAME" | cut -f1)
log "Backup completed successfully"
log "Backup name: $BACKUP_NAME"
log "Backup size: $BACKUP_SIZE"
log "Backup location: $BACKUP_DIR"

# List all backups
log "Available backups:"
ls -lh "$BACKUP_DIR"/archer_backup_*.tar.gz.enc | awk '{print $9, $5}' | tail -n 7

exit 0