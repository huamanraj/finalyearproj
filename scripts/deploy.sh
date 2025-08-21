#!/bin/bash

# Video Dubbing Pipeline Deployment Script

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
ENVIRONMENT=${1:-production}
COMPOSE_FILE="docker-compose.prod.yml"

echo -e "${GREEN}🚀 Starting deployment for ${ENVIRONMENT} environment${NC}"

# Check if Docker and Docker Compose are installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed${NC}"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}❌ Docker Compose is not installed${NC}"
    exit 1
fi

# Check if required directories exist
echo -e "${YELLOW}📁 Checking directory structure...${NC}"
required_dirs=("models" "logs" "nginx")
for dir in "${required_dirs[@]}"; do
    if [ ! -d "$dir" ]; then
        echo -e "${YELLOW}📁 Creating directory: $dir${NC}"
        mkdir -p "$dir"
    fi
done

# Check if models are downloaded
echo -e "${YELLOW}🤖 Checking AI models...${NC}"
if [ ! -d "models/whisper" ] || [ ! -d "models/translation" ] || [ ! -d "models/tts" ]; then
    echo -e "${YELLOW}⚠️  AI models not found. Please download them first:${NC}"
    echo "1. Whisper model: python -c \"import whisper; whisper.load_model('small')\""
    echo "2. IndictTrans2 model: huggingface-cli download ai4bharat/indictrans2-en-indic-1B"
    echo "3. Indic-TTS models: Download from appropriate sources"
    echo ""
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Build and start services
echo -e "${YELLOW}🔨 Building and starting services...${NC}"
docker-compose -f $COMPOSE_FILE down --remove-orphans
docker-compose -f $COMPOSE_FILE build --no-cache
docker-compose -f $COMPOSE_FILE up -d

# Wait for services to be healthy
echo -e "${YELLOW}⏳ Waiting for services to be healthy...${NC}"
sleep 30

# Check service health
services=("backend" "frontend" "redis")
for service in "${services[@]}"; do
    echo -e "${YELLOW}🔍 Checking $service health...${NC}"
    if docker-compose -f $COMPOSE_FILE ps $service | grep -q "Up (healthy)"; then
        echo -e "${GREEN}✅ $service is healthy${NC}"
    else
        echo -e "${RED}❌ $service is not healthy${NC}"
        docker-compose -f $COMPOSE_FILE logs $service
    fi
done

# Test API endpoints
echo -e "${YELLOW}🧪 Testing API endpoints...${NC}"
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Backend API is responding${NC}"
else
    echo -e "${RED}❌ Backend API is not responding${NC}"
fi

if curl -f http://localhost/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Frontend is responding${NC}"
else
    echo -e "${RED}❌ Frontend is not responding${NC}"
fi

# Show running services
echo -e "${YELLOW}📊 Running services:${NC}"
docker-compose -f $COMPOSE_FILE ps

# Show logs
echo -e "${YELLOW}📝 Recent logs:${NC}"
docker-compose -f $COMPOSE_FILE logs --tail=20

echo -e "${GREEN}🎉 Deployment completed!${NC}"
echo -e "${GREEN}🌐 Frontend: http://localhost${NC}"
echo -e "${GREEN}🔧 Backend API: http://localhost:8000${NC}"
echo -e "${GREEN}📊 API Docs: http://localhost:8000/docs${NC}"

if docker-compose -f $COMPOSE_FILE ps prometheus | grep -q "Up"; then
    echo -e "${GREEN}📈 Prometheus: http://localhost:9090${NC}"
fi

if docker-compose -f $COMPOSE_FILE ps grafana | grep -q "Up"; then
    echo -e "${GREEN}📊 Grafana: http://localhost:3001 (admin/admin)${NC}"
fi

echo ""
echo -e "${YELLOW}💡 Useful commands:${NC}"
echo "  View logs: docker-compose -f $COMPOSE_FILE logs -f [service]"
echo "  Stop services: docker-compose -f $COMPOSE_FILE down"
echo "  Restart service: docker-compose -f $COMPOSE_FILE restart [service]"
echo "  Scale backend: docker-compose -f $COMPOSE_FILE up -d --scale backend=3"