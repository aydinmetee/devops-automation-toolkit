#!/bin/bash

# ==============================================================================
# Database Backup Script
# ==============================================================================
# Description: Backs up a PostgreSQL or MySQL database running in a Docker container.
#              Compresses the output and enforces a 7-day retention policy.
# ==============================================================================

# 1. Safety First: Fail on error, unset variables, and pipe failures
set -euo pipefail

# ==============================================================================
# Configuration
# ==============================================================================
DB_TYPE="${DB_TYPE:-postgres}"       # Options: postgres, mysql
DB_NAME="${DB_NAME:-my_finance_db}"
DB_USER="${DB_USER:-postgres}"
DB_PASSWORD="${DB_PASSWORD:-}"       # Optional for Postgres (defaults to trust/env), required for MySQL if set
CONTAINER_NAME="${CONTAINER_NAME:-postgres_container}"
BACKUP_DIR="${BACKUP_DIR:-./backups}"
RETENTION_DAYS=7
DATE_TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="${BACKUP_DIR}/${DB_NAME}_${DATE_TIMESTAMP}.sql.gz"

# ==============================================================================
# Helper Functions
# ==============================================================================

log() {
    local level=$1
    local message=$2
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] ${level}: ${message}"
}

error_exit() {
    log "ERROR" "$1"
    exit 1
}

# ==============================================================================
# Main Execution
# ==============================================================================

log "INFO" "Backup process started for DB: ${DB_NAME} (Type: ${DB_TYPE})"

# Ensure backup directory exists
if [[ ! -d "${BACKUP_DIR}" ]]; then
    log "INFO" "Creating backup directory: ${BACKUP_DIR}"
    mkdir -p "${BACKUP_DIR}" || error_exit "Failed to create backup directory."
fi

# Determine Backup Command based on DB_TYPE
case "${DB_TYPE}" in
    postgres)
        DUMP_CMD="docker exec ${CONTAINER_NAME} pg_dump -U ${DB_USER} ${DB_NAME}"
        ;;
    mysql)
        PASS_ARG=""
        if [[ -n "${DB_PASSWORD}" ]]; then
            PASS_ARG="-p${DB_PASSWORD}"
        fi
        DUMP_CMD="docker exec ${CONTAINER_NAME} mysqldump -u ${DB_USER} ${PASS_ARG} ${DB_NAME}"
        ;;
    *)
        error_exit "Unsupported DB_TYPE: ${DB_TYPE}. Use 'postgres' or 'mysql'."
        ;;
esac

# Perform Backup
log "INFO" "Starting backup from container: ${CONTAINER_NAME}..."

if eval "${DUMP_CMD}" | gzip > "${BACKUP_FILE}"; then
    log "INFO" "Backup successful! File saved to: ${BACKUP_FILE}"
    
    if [[ ! -s "${BACKUP_FILE}" ]]; then
         rm -f "${BACKUP_FILE}"
         error_exit "Backup file is empty. The dump command may have failed silently."
    fi
else
    if [[ -f "${BACKUP_FILE}" ]]; then
        rm -f "${BACKUP_FILE}"
    fi
    error_exit "Backup command failed. Check container status, DB type, and credentials."
fi

log "INFO" "Running retention policy cleanup (older than ${RETENTION_DAYS} days)..."

if find "${BACKUP_DIR}" -name "*.sql.gz" -mtime +${RETENTION_DAYS} -type f -delete; then
   log "INFO" "Cleanup complete."
else
   log "WARNING" "Cleanup command encountered an issue, but backup is safe."
fi

log "INFO" "Backup process completed successfully."
