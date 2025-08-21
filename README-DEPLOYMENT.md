# Video Dubbing Pipeline - Production Deployment Guide

This guide covers deploying the Video Dubbing Pipeline in a production environment.

## Prerequisites

- Docker and Docker Compose installed
- At least 16GB RAM (for AI models)
- 50GB+ free disk space
- Linux/Unix environment (for shell scripts)

## Quick Start

1. **Clone and Setup**
   ```bash
   git clone <repository-url>
   cd video-dubbing-pipeline
   ```

2. **Download AI Models**
   ```bash
   ./scripts/setup-models.sh
   ```

3. **Configure Environment**
   ```bash
   cp .env.production .env
   # Edit .env with your production settings
   ```

4. **Deploy**
   ```bash
   ./scripts/deploy.sh production
   ```

## Detailed Setup

### 1. AI Models Setup

The application requires several AI models to function:

- **Whisper** (Speech Recognition): ~461 MB
- **IndictTrans2** (Translation): ~4.2 GB  
- **Indic-TTS** (Text-to-Speech): ~2 GB per language

Run the setup script:
```bash
./scripts/setup-models.sh
```

For manual setup, see the model-specific instructions in the script output.

### 2. Environment Configuration

Copy the production environment template:
```bash
cp .env.production .env
```

Key settings to configure:

```bash
# Security
SECRET_KEY=your-unique-secret-key-here

# Domain/CORS
CORS_ORIGINS=https://yourdomain.com

# Performance
WORKERS=4
MAX_CONCURRENT_JOBS=3

# Storage limits
MAX_FILE_SIZE_MB=500
MAX_STORAGE_GB=100
```

### 3. SSL/HTTPS Setup (Optional)

For HTTPS support:

1. Place SSL certificates in `nginx/ssl/`:
   ```
   nginx/ssl/cert.pem
   nginx/ssl/key.pem
   ```

2. Uncomment HTTPS server block in `frontend/nginx.conf`

3. Update environment variables:
   ```bash
   SSL_CERT_PATH=./nginx/ssl/cert.pem
   SSL_KEY_PATH=./nginx/ssl/key.pem
   ```

### 4. Production Deployment

Deploy using Docker Compose:
```bash
./scripts/deploy.sh production
```

This will:
- Build optimized Docker images
- Start all services with health checks
- Configure nginx with production settings
- Set up monitoring (optional)

### 5. Monitoring Setup (Optional)

The deployment includes Prometheus and Grafana for monitoring:

- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3001 (admin/admin)

To enable monitoring, ensure these services are uncommented in `docker-compose.prod.yml`.

## Service Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Nginx         │    │   FastAPI       │    │   Redis         │
│   (Frontend)    │◄──►│   (Backend)     │◄──►│   (Queue)       │
│   Port 80/443   │    │   Port 8000     │    │   Port 6379     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Static Files  │    │   AI Models     │    │   Job Queue     │
│   React Build   │    │   Processing    │    │   Status        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Scaling

### Horizontal Scaling

Scale backend workers:
```bash
docker-compose -f docker-compose.prod.yml up -d --scale backend=3
```

### Vertical Scaling

Adjust resource limits in `docker-compose.prod.yml`:
```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          memory: 8G
          cpus: '4'
```

## Backup and Recovery

### Automated Backup

```bash
./scripts/backup.sh
```

This backs up:
- Redis data (job queue/status)
- AI models
- Configuration files
- Application logs
- Application code

### Restore from Backup

```bash
./scripts/restore.sh backups/video_dubbing_backup_YYYYMMDD_HHMMSS.tar.gz
```

### Manual Backup

```bash
# Backup Redis data
docker-compose -f docker-compose.prod.yml exec redis redis-cli BGSAVE

# Backup models and config
tar -czf backup.tar.gz models/ logs/ *.yml *.conf
```

## Maintenance

### Log Management

View logs:
```bash
# All services
docker-compose -f docker-compose.prod.yml logs -f

# Specific service
docker-compose -f docker-compose.prod.yml logs -f backend
```

Log rotation is handled automatically by Docker.

### Health Checks

Check service health:
```bash
# Backend API
curl http://localhost:8000/health

# Frontend
curl http://localhost/health

# Redis
docker-compose -f docker-compose.prod.yml exec redis redis-cli ping
```

### Model Management

Check model status:
```bash
curl http://localhost:8000/api/models/health
```

Load/unload models:
```bash
# Load all models
curl -X POST http://localhost:8000/api/models/load-all

# Unload specific model
curl -X POST http://localhost:8000/api/models/unload/whisper-small
```

### Database Maintenance

Redis maintenance:
```bash
# Check memory usage
docker-compose -f docker-compose.prod.yml exec redis redis-cli info memory

# Cleanup expired keys
docker-compose -f docker-compose.prod.yml exec redis redis-cli --scan --pattern "job:*" | head -100 | xargs docker-compose -f docker-compose.prod.yml exec redis redis-cli del
```

## Security

### Network Security

- All services run in isolated Docker network
- Only necessary ports exposed
- Nginx handles SSL termination

### File Security

- Temporary files cleaned up automatically
- Output files have configurable retention
- Models stored read-only

### API Security

- Rate limiting enabled
- CORS configured for specific origins
- Input validation on all endpoints

## Troubleshooting

### Common Issues

1. **Out of Memory**
   ```bash
   # Check memory usage
   docker stats
   
   # Reduce concurrent jobs
   # Edit .env: MAX_CONCURRENT_JOBS=1
   ```

2. **Models Not Loading**
   ```bash
   # Check model files
   ls -la models/
   
   # Test model loading
   python3 models/test_models.py
   ```

3. **Redis Connection Issues**
   ```bash
   # Check Redis status
   docker-compose -f docker-compose.prod.yml ps redis
   
   # Check Redis logs
   docker-compose -f docker-compose.prod.yml logs redis
   ```

4. **Upload Failures**
   ```bash
   # Check nginx upload limits
   grep client_max_body_size frontend/nginx.conf
   
   # Check disk space
   df -h
   ```

### Performance Tuning

1. **CPU Optimization**
   - Adjust `WORKERS` in .env
   - Use CPU affinity in docker-compose

2. **Memory Optimization**
   - Reduce model precision
   - Implement model swapping
   - Adjust Redis memory limits

3. **Storage Optimization**
   - Use SSD for models and temp files
   - Implement file compression
   - Regular cleanup of old files

## Support

For issues and questions:

1. Check logs: `docker-compose -f docker-compose.prod.yml logs`
2. Verify model setup: `python3 models/test_models.py`
3. Test API endpoints: `curl http://localhost:8000/docs`
4. Check system resources: `docker stats`

## Updates

To update the application:

1. **Backup current deployment**
   ```bash
   ./scripts/backup.sh
   ```

2. **Pull latest code**
   ```bash
   git pull origin main
   ```

3. **Rebuild and deploy**
   ```bash
   ./scripts/deploy.sh production
   ```

4. **Verify deployment**
   ```bash
   curl http://localhost:8000/health
   curl http://localhost/health
   ```