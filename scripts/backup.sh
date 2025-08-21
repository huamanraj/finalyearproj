#!/bin/bash

# Backup script for Video Dubbing Pipeline

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
BACKUP_DIR="./backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_NAME="video_dubbing_backup_$TIMESTAMP"
COMPOSE_FILE="docker-compose.prod.yml"

echo -e "${GREEN}💾 Starting backup process...${NC}"

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Create backup subdirectory
CURRENT_BACKUP_DIR="$BACKUP_DIR/$BACKUP_NAME"
mkdir -p "$CURRENT_BACKUP_DIR"

echo -e "${YELLOW}📁 Backup directory: $CURRENT_BACKUP_DIR${NC}"

# Backup Redis data
echo -e "${YELLOW}🔴 Backing up Redis data...${NC}"
if docker-compose -f $COMPOSE_FILE ps redis | grep -q "Up"; then
    docker-compose -f $COMPOSE_FILE exec -T redis redis-cli BGSAVE
    sleep 5
    docker cp $(docker-compose -f $COMPOSE_FILE ps -q redis):/data/dump.rdb "$CURRENT_BACKUP_DIR/redis_dump.rdb"
    echo -e "${GREEN}✅ Redis data backed up${NC}"
else
    echo -e "${YELLOW}⚠️  Redis container not running, skipping Redis backup${NC}"
fi

# Backup models (if they exist)
echo -e "${YELLOW}🤖 Backing up AI models...${NC}"
if [ -d "models" ]; then
    tar -czf "$CURRENT_BACKUP_DIR/models.tar.gz" models/
    echo -e "${GREEN}✅ AI models backed up${NC}"
else
    echo -e "${YELLOW}⚠️  Models directory not found, skipping models backup${NC}"
fi

# Backup configuration files
echo -e "${YELLOW}⚙️  Backing up configuration files...${NC}"
CONFIG_FILES=(
    "docker-compose.yml"
    "docker-compose.prod.yml"
    ".env"
    ".env.example"
    "nginx.conf"
    "redis/redis.conf"
    "monitoring/prometheus.yml"
)

mkdir -p "$CURRENT_BACKUP_DIR/config"
for file in "${CONFIG_FILES[@]}"; do
    if [ -f "$file" ]; then
        cp "$file" "$CURRENT_BACKUP_DIR/config/"
        echo "  ✅ $file"
    fi
done

# Backup logs
echo -e "${YELLOW}📝 Backing up logs...${NC}"
if [ -d "logs" ]; then
    tar -czf "$CURRENT_BACKUP_DIR/logs.tar.gz" logs/
    echo -e "${GREEN}✅ Logs backed up${NC}"
else
    echo -e "${YELLOW}⚠️  Logs directory not found, skipping logs backup${NC}"
fi

# Backup application code (optional)
echo -e "${YELLOW}💻 Backing up application code...${NC}"
tar -czf "$CURRENT_BACKUP_DIR/application.tar.gz" \
    --exclude="node_modules" \
    --exclude="__pycache__" \
    --exclude=".git" \
    --exclude="models" \
    --exclude="logs" \
    --exclude="temp_files" \
    --exclude="output_files" \
    --exclude="backups" \
    backend/ frontend/ scripts/
echo -e "${GREEN}✅ Application code backed up${NC}"

# Create backup manifest
echo -e "${YELLOW}📋 Creating backup manifest...${NC}"
cat > "$CURRENT_BACKUP_DIR/manifest.txt" << EOF
Video Dubbing Pipeline Backup
=============================
Backup Date: $(date)
Backup Name: $BACKUP_NAME
Hostname: $(hostname)
Docker Compose File: $COMPOSE_FILE

Contents:
- Redis data: $([ -f "$CURRENT_BACKUP_DIR/redis_dump.rdb" ] && echo "✅ Included" || echo "❌ Not included")
- AI Models: $([ -f "$CURRENT_BACKUP_DIR/models.tar.gz" ] && echo "✅ Included" || echo "❌ Not included")
- Configuration: $([ -d "$CURRENT_BACKUP_DIR/config" ] && echo "✅ Included" || echo "❌ Not included")
- Logs: $([ -f "$CURRENT_BACKUP_DIR/logs.tar.gz" ] && echo "✅ Included" || echo "❌ Not included")
- Application Code: $([ -f "$CURRENT_BACKUP_DIR/application.tar.gz" ] && echo "✅ Included" || echo "❌ Not included")

Restore Instructions:
1. Extract application code: tar -xzf application.tar.gz
2. Restore configuration files from config/ directory
3. Restore Redis data: docker cp redis_dump.rdb container:/data/
4. Extract models: tar -xzf models.tar.gz
5. Extract logs: tar -xzf logs.tar.gz
6. Restart services: docker-compose -f $COMPOSE_FILE up -d

Total Backup Size: $(du -sh "$CURRENT_BACKUP_DIR" | cut -f1)
EOF

# Calculate backup size
BACKUP_SIZE=$(du -sh "$CURRENT_BACKUP_DIR" | cut -f1)

# Create compressed archive of entire backup
echo -e "${YELLOW}🗜️  Creating compressed backup archive...${NC}"
cd "$BACKUP_DIR"
tar -czf "$BACKUP_NAME.tar.gz" "$BACKUP_NAME/"
rm -rf "$BACKUP_NAME/"
cd - > /dev/null

ARCHIVE_SIZE=$(du -sh "$BACKUP_DIR/$BACKUP_NAME.tar.gz" | cut -f1)

echo -e "${GREEN}✅ Backup completed successfully!${NC}"
echo -e "${GREEN}📦 Backup archive: $BACKUP_DIR/$BACKUP_NAME.tar.gz${NC}"
echo -e "${GREEN}📏 Archive size: $ARCHIVE_SIZE${NC}"

# Cleanup old backups (keep last 5)
echo -e "${YELLOW}🧹 Cleaning up old backups...${NC}"
cd "$BACKUP_DIR"
ls -t video_dubbing_backup_*.tar.gz | tail -n +6 | xargs -r rm
REMAINING_BACKUPS=$(ls -1 video_dubbing_backup_*.tar.gz 2>/dev/null | wc -l)
echo -e "${GREEN}✅ Cleanup completed. Remaining backups: $REMAINING_BACKUPS${NC}"
cd - > /dev/null

echo ""
echo -e "${YELLOW}💡 Restore instructions:${NC}"
echo "1. Extract backup: tar -xzf $BACKUP_DIR/$BACKUP_NAME.tar.gz"
echo "2. Follow instructions in manifest.txt"
echo ""
echo -e "${YELLOW}💡 Automated restore:${NC}"
echo "./scripts/restore.sh $BACKUP_DIR/$BACKUP_NAME.tar.gz"