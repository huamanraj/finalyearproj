# Debugging Guide

This comprehensive guide will help you debug issues in the Video Dubbing Pipeline. Whether you're facing setup problems, runtime errors, or performance issues, this guide has you covered.

## 🔍 Quick Debugging Checklist

Before diving deep, try these quick fixes:

```bash
# 1. Check if all services are running
docker-compose ps

# 2. Check service health
curl http://localhost:8000/health
curl http://localhost:3000

# 3. View recent logs
docker-compose logs --tail=50

# 4. Restart services
docker-compose restart

# 5. Check disk space and memory
df -h
free -h
```

## 🐳 Docker Debugging

### Container Issues

#### Check Container Status
```bash
# List all containers
docker-compose ps

# Check specific container
docker-compose ps backend

# View container details
docker inspect video-dubbing-pipeline_backend_1
```

#### Container Won't Start
```bash
# Check container logs
docker-compose logs backend

# Check for port conflicts
netstat -tulpn | grep :8000
netstat -tulpn | grep :3000

# Remove and recreate containers
docker-compose down
docker-compose up --build
```

#### Container Keeps Restarting
```bash
# Check exit codes
docker-compose ps

# View detailed logs
docker-compose logs -f backend

# Check resource usage
docker stats

# Common fixes:
# - Increase memory limit in docker-compose.yml
# - Fix configuration errors
# - Ensure all dependencies are available
```

### Docker Compose Issues

#### Services Not Communicating
```bash
# Check network connectivity
docker-compose exec backend ping redis
docker-compose exec frontend ping backend

# Check environment variables
docker-compose exec backend env | grep REDIS_URL

# Verify service names in docker-compose.yml
```

#### Volume Mount Issues
```bash
# Check volume mounts
docker-compose exec backend ls -la /app/models
docker-compose exec backend ls -la /app/temp_files

# Fix permissions (Linux)
sudo chown -R $USER:$USER ./models ./temp_files ./output_files
```

## 🔧 Backend Debugging

### API Issues

#### API Not Responding
```bash
# Check if FastAPI is running
curl -v http://localhost:8000/health

# Check backend logs
docker-compose logs -f backend

# Test specific endpoints
curl -X POST http://localhost:8000/api/models/health
```

#### 500 Internal Server Error
```bash
# Enable debug logging
# Edit .env: LOG_LEVEL=DEBUG

# Check detailed logs
docker-compose logs -f backend

# Common causes:
# - Missing environment variables
# - Database connection issues
# - Model loading failures
# - File permission problems
```

#### Upload Failures
```bash
# Check file size limits
curl -X POST http://localhost:8000/api/videos/upload \
  -F "file=@test.mp4" \
  -F "target_language=hindi" \
  -v

# Check temp directory permissions
docker-compose exec backend ls -la /app/temp_files

# Check disk space
docker-compose exec backend df -h
```

### Python/FastAPI Debugging

#### Enable Debug Mode
```python
# In main.py, add debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Or set environment variable
LOG_LEVEL=DEBUG
```

#### Debug with Print Statements
```python
# Add debug prints in services
def process_job(self, job_id: str):
    print(f"DEBUG: Processing job {job_id}")
    # ... rest of function
```

#### Use Python Debugger
```python
# Add breakpoint in code
import pdb; pdb.set_trace()

# Or use debugpy for remote debugging
import debugpy
debugpy.listen(5678)
debugpy.wait_for_client()
```

#### Memory Issues
```bash
# Check memory usage
docker stats

# Monitor Python memory usage
docker-compose exec backend python -c "
import psutil
print(f'Memory: {psutil.virtual_memory().percent}%')
print(f'Available: {psutil.virtual_memory().available / 1024**3:.1f}GB')
"

# Common fixes:
# - Reduce model precision
# - Implement model unloading
# - Increase container memory limits
```

### AI Model Issues

#### Models Not Loading
```bash
# Check model files
docker-compose exec backend ls -la /app/models/

# Test model loading manually
docker-compose exec backend python -c "
import whisper
model = whisper.load_model('small')
print('Whisper loaded successfully')
"

# Check model health endpoint
curl -X POST http://localhost:8000/api/models/health
```

#### Whisper Issues
```bash
# Test Whisper directly
docker-compose exec backend python -c "
import whisper
import torch
print(f'PyTorch version: {torch.__version__}')
print(f'CUDA available: {torch.cuda.is_available()}')
model = whisper.load_model('small')
print('Whisper model loaded')
"
```

#### Translation Model Issues
```bash
# Test IndictTrans2
docker-compose exec backend python -c "
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
tokenizer = AutoTokenizer.from_pretrained('ai4bharat/indictrans2-en-indic-1B', trust_remote_code=True)
print('IndictTrans2 tokenizer loaded')
"
```

#### TTS Model Issues
```bash
# Check TTS model directories
docker-compose exec backend ls -la /app/models/tts/

# Test TTS functionality
docker-compose exec backend python -c "
from app.services.text_to_speech import TextToSpeechService
tts = TextToSpeechService()
print('TTS service initialized')
"
```

### Redis Issues

#### Redis Connection Problems
```bash
# Test Redis connectivity
docker-compose exec backend redis-cli -h redis ping

# Check Redis logs
docker-compose logs redis

# Test from Python
docker-compose exec backend python -c "
import redis
r = redis.from_url('redis://redis:6379')
print(r.ping())
"
```

#### Job Queue Issues
```bash
# Check job queue length
docker-compose exec redis redis-cli llen job_queue

# View jobs in queue
docker-compose exec redis redis-cli lrange job_queue 0 -1

# Check job data
docker-compose exec redis redis-cli get job:your-job-id
```

## 🎨 Frontend Debugging

### React Development Issues

#### Development Server Won't Start
```bash
# Check Node.js version
node --version  # Should be 18+

# Clear npm cache
npm cache clean --force

# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install

# Check for port conflicts
netstat -tulpn | grep :3000
```

#### Build Failures
```bash
# Check for TypeScript errors
npm run type-check

# Check for linting errors
npm run lint

# Build with verbose output
npm run build --verbose

# Common fixes:
# - Fix TypeScript type errors
# - Update dependencies
# - Clear build cache
```

### Browser Debugging

#### Use Browser Developer Tools
```javascript
// Open browser console (F12)
// Check for JavaScript errors
// Network tab for API call failures
// React Developer Tools for component debugging
```

#### API Call Issues
```javascript
// Check network requests in browser dev tools
// Look for CORS errors
// Verify API endpoints are correct

// Test API calls manually
fetch('http://localhost:8000/health')
  .then(response => response.json())
  .then(data => console.log(data))
  .catch(error => console.error('Error:', error));
```

#### State Management Issues
```javascript
// Use React Developer Tools
// Check component state and props
// Verify context values
// Check React Query cache

// Debug context state
console.log('App State:', useApp().state);
```

### Common Frontend Issues

#### CORS Errors
```bash
# Check backend CORS configuration
# In backend/main.py:
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

#### File Upload Issues
```javascript
// Check file size limits
const MAX_SIZE = 500 * 1024 * 1024; // 500MB

// Debug file validation
console.log('File size:', file.size);
console.log('File type:', file.type);
console.log('File name:', file.name);
```

#### Progress Updates Not Working
```javascript
// Check WebSocket/polling configuration
// Verify job status API calls
// Check React Query refetch intervals

// Debug progress updates
useEffect(() => {
  console.log('Job status updated:', job);
}, [job]);
```

## 🚀 Performance Debugging

### Backend Performance

#### Slow API Responses
```bash
# Enable request timing logs
# Add middleware to log request duration

# Check database query performance
# Monitor Redis response times

# Profile Python code
docker-compose exec backend python -m cProfile -s cumulative your_script.py
```

#### Memory Leaks
```bash
# Monitor memory usage over time
docker stats --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}"

# Use memory profiler
pip install memory-profiler
python -m memory_profiler your_script.py
```

#### High CPU Usage
```bash
# Check CPU usage
docker stats

# Profile CPU usage
docker-compose exec backend python -c "
import psutil
print(f'CPU usage: {psutil.cpu_percent(interval=1)}%')
"

# Common causes:
# - Inefficient algorithms
# - Blocking operations
# - Too many concurrent jobs
```

### Frontend Performance

#### Slow Page Loads
```javascript
// Use browser Performance tab
// Check bundle size
npm run build -- --analyze

// Optimize images and assets
// Implement code splitting
// Use React.memo for expensive components
```

#### Memory Leaks
```javascript
// Use browser Memory tab
// Check for event listener leaks
// Verify useEffect cleanup

// Debug memory usage
useEffect(() => {
  const interval = setInterval(() => {
    console.log('Memory usage:', performance.memory);
  }, 5000);
  
  return () => clearInterval(interval);
}, []);
```

## 🔧 System-Level Debugging

### Resource Issues

#### Disk Space Problems
```bash
# Check disk usage
df -h

# Find large files
du -sh * | sort -hr

# Clean up Docker
docker system prune -a

# Clean up application files
rm -rf temp_files/* output_files/*
```

#### Memory Issues
```bash
# Check system memory
free -h

# Check swap usage
swapon --show

# Monitor memory usage
htop

# Increase swap if needed (Linux)
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

#### Network Issues
```bash
# Check port availability
netstat -tulpn | grep :8000

# Test network connectivity
ping google.com
curl -I http://localhost:8000

# Check firewall rules (Linux)
sudo ufw status
```

## 🧪 Testing and Validation

### Automated Testing
```bash
# Run backend tests
cd backend
pytest -v

# Run frontend tests
cd frontend
npm test

# Run integration tests
pytest tests/test_integration.py -v
```

### Manual Testing
```bash
# Test complete workflow
# 1. Upload video
curl -X POST http://localhost:8000/api/videos/upload \
  -F "file=@test.mp4" \
  -F "target_language=hindi"

# 2. Check job status
curl http://localhost:8000/api/jobs/{job_id}/status

# 3. Download result
curl http://localhost:8000/api/jobs/{job_id}/download -o result.mp4
```

## 📊 Monitoring and Logging

### Log Analysis
```bash
# Backend logs
docker-compose logs -f backend | grep ERROR

# Frontend logs (browser console)
# Check for JavaScript errors and warnings

# System logs (Linux)
journalctl -f -u docker

# Application-specific logs
tail -f logs/app.log
```

### Health Monitoring
```bash
# Check all service health
curl http://localhost:8000/health
curl http://localhost:3000/health
curl http://localhost:8000/api/models/health

# Monitor resource usage
docker stats --no-stream
```

## 🆘 Common Issues and Solutions

### Issue: "Connection refused" errors
**Solution:**
```bash
# Check if services are running
docker-compose ps

# Restart services
docker-compose restart

# Check network connectivity
docker-compose exec backend ping redis
```

### Issue: "Out of memory" errors
**Solution:**
```bash
# Increase Docker memory limits
# Edit docker-compose.yml:
services:
  backend:
    deploy:
      resources:
        limits:
          memory: 8G

# Or reduce concurrent jobs
# Edit .env: MAX_CONCURRENT_JOBS=1
```

### Issue: Models not loading
**Solution:**
```bash
# Download models
./scripts/setup-models.sh

# Check model files
ls -la models/

# Test model loading
python models/test_models.py
```

### Issue: Upload failures
**Solution:**
```bash
# Check file size limits
# Edit .env: MAX_FILE_SIZE_MB=1000

# Check disk space
df -h

# Check permissions
chmod 755 temp_files/ output_files/
```

### Issue: Slow processing
**Solution:**
```bash
# Use GPU acceleration (if available)
# Install CUDA-enabled PyTorch

# Reduce model precision
# Use quantized models

# Increase worker processes
# Edit .env: WORKERS=4
```

## 🛠️ Advanced Debugging Techniques

### Remote Debugging
```python
# Backend remote debugging with debugpy
import debugpy
debugpy.listen(("0.0.0.0", 5678))
debugpy.wait_for_client()

# Connect from VS Code or PyCharm
```

### Database Debugging
```bash
# Connect to Redis CLI
docker-compose exec redis redis-cli

# Monitor Redis commands
docker-compose exec redis redis-cli monitor

# Check Redis memory usage
docker-compose exec redis redis-cli info memory
```

### Network Debugging
```bash
# Capture network traffic
sudo tcpdump -i any port 8000

# Check DNS resolution
nslookup localhost

# Test with curl verbose mode
curl -v http://localhost:8000/health
```

## 📚 Getting Help

### Internal Resources
1. **Check logs first**: `docker-compose logs -f`
2. **Test API endpoints**: Use `/docs` for interactive testing
3. **Run health checks**: `/health` and `/api/models/health`
4. **Check test files**: Look at test cases for usage examples

### External Resources
1. **FastAPI docs**: https://fastapi.tiangolo.com/
2. **React docs**: https://react.dev/
3. **Docker docs**: https://docs.docker.com/
4. **Redis docs**: https://redis.io/documentation

### Community Support
1. **GitHub Issues**: Report bugs and ask questions
2. **Stack Overflow**: Search for similar issues
3. **Discord/Slack**: Join community channels

---

**Remember**: Debugging is a skill that improves with practice. Start with the simple checks, read the logs carefully, and don't hesitate to add debug prints or breakpoints to understand what's happening in your code! 🐛➡️✨