# System Architecture

This document provides a comprehensive overview of the Video Dubbing Pipeline's architecture, including system design, data flow, and component interactions.

## 🏗️ High-Level Architecture

The Video Dubbing Pipeline follows a microservices architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "Client Layer"
        UI[React Frontend<br/>TypeScript + Material-UI]
    end
    
    subgraph "API Gateway Layer"
        NGINX[Nginx Reverse Proxy<br/>Load Balancer + SSL]
    end
    
    subgraph "Application Layer"
        API[FastAPI Backend<br/>Python + Pydantic]
        WORKER[Background Workers<br/>Job Processing]
    end
    
    subgraph "Processing Layer"
        PIPELINE[Processing Pipeline<br/>AI Model Orchestration]
        AUDIO[Audio Extraction<br/>FFmpeg]
        ASR[Speech Recognition<br/>Whisper]
        TRANS[Translation<br/>IndictTrans2]
        TTS[Text-to-Speech<br/>Indic-TTS]
        MERGE[Video Merge<br/>FFmpeg]
    end
    
    subgraph "Data Layer"
        REDIS[Redis<br/>Job Queue + Cache]
        FILES[File System<br/>Videos + Models]
    end
    
    UI --> NGINX
    NGINX --> API
    API --> WORKER
    WORKER --> PIPELINE
    PIPELINE --> AUDIO
    AUDIO --> ASR
    ASR --> TRANS
    TRANS --> TTS
    TTS --> MERGE
    API <--> REDIS
    WORKER <--> REDIS
    PIPELINE <--> FILES
```

## 🎯 System Components

### 1. Frontend Layer (React + TypeScript)

#### Component Architecture
```
Frontend/
├── Pages (Route Components)
│   ├── HomePage - Landing and upload interface
│   ├── JobsPage - Job monitoring dashboard
│   └── ModelsPage - AI model management
├── Components (Reusable UI)
│   ├── VideoUpload - File upload with validation
│   ├── ProcessingProgress - Real-time progress tracking
│   ├── ResultsPanel - Download and results display
│   └── Common - Shared UI components
├── Services (API Integration)
│   ├── API Client - HTTP communication layer
│   ├── Video Service - Upload and validation
│   ├── Job Service - Status and management
│   └── Model Service - Health monitoring
└── State Management
    ├── React Context - Global application state
    ├── React Query - Server state caching
    └── Custom Hooks - Reusable state logic
```

#### Key Features
- **Responsive Design**: Mobile-first approach with Material-UI
- **Real-time Updates**: WebSocket/polling for job progress
- **Error Handling**: Comprehensive error boundaries and user feedback
- **Type Safety**: Full TypeScript coverage with strict typing
- **Performance**: Code splitting, lazy loading, and optimization

### 2. API Gateway Layer (Nginx)

#### Responsibilities
- **Reverse Proxy**: Route requests to appropriate services
- **Load Balancing**: Distribute traffic across backend instances
- **SSL Termination**: Handle HTTPS encryption/decryption
- **Rate Limiting**: Protect against abuse and DoS attacks
- **Static File Serving**: Serve frontend assets efficiently
- **Compression**: Gzip compression for better performance

#### Configuration Highlights
```nginx
# Rate limiting for API endpoints
limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
limit_req_zone $binary_remote_addr zone=upload:10m rate=2r/s;

# Large file upload support
client_max_body_size 500M;

# Proxy configuration with timeouts
proxy_connect_timeout 60s;
proxy_send_timeout 300s;
proxy_read_timeout 300s;
```

### 3. Backend Layer (FastAPI + Python)

#### Service Architecture
```
Backend/
├── API Layer
│   ├── Endpoints - REST API definitions
│   ├── Middleware - CORS, authentication, logging
│   └── Validation - Request/response validation
├── Business Logic
│   ├── Processing Pipeline - Main orchestration
│   ├── Job Manager - Queue and status management
│   ├── File Manager - Upload and storage handling
│   └── Model Manager - AI model lifecycle
├── AI Services
│   ├── Audio Extraction - FFmpeg integration
│   ├── Speech Recognition - Whisper integration
│   ├── Translation - IndictTrans2 integration
│   ├── Text-to-Speech - Indic-TTS integration
│   └── Video Merge - FFmpeg integration
└── Infrastructure
    ├── Configuration - Environment management
    ├── Exceptions - Error handling
    └── Background Tasks - Async job processing
```

#### Key Features
- **Async Processing**: Non-blocking I/O with asyncio
- **Type Safety**: Pydantic models for data validation
- **Dependency Injection**: Clean service dependencies
- **Error Handling**: Structured exception handling
- **Monitoring**: Health checks and metrics collection

### 4. Processing Pipeline

The core AI processing pipeline consists of 5 sequential stages:

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Queue
    participant Pipeline
    participant Models
    participant Storage

    Client->>API: Upload Video + Language
    API->>Queue: Create Job
    API->>Client: Job ID + Status
    
    Queue->>Pipeline: Process Job
    Pipeline->>Models: 1. Extract Audio (FFmpeg)
    Pipeline->>Models: 2. Speech Recognition (Whisper)
    Pipeline->>Models: 3. Translation (IndictTrans2)
    Pipeline->>Models: 4. Text-to-Speech (Indic-TTS)
    Pipeline->>Models: 5. Video Merge (FFmpeg)
    Pipeline->>Storage: Save Result
    Pipeline->>Queue: Update Status
    
    Client->>API: Poll Status
    API->>Queue: Get Status
    Queue->>API: Job Complete
    API->>Client: Download Link
```

#### Stage Details

**Stage 1: Audio Extraction**
- Input: Video file (MP4, AVI, MOV, MKV)
- Process: FFmpeg extracts audio as 16kHz mono WAV
- Output: Audio file optimized for speech recognition
- Duration: ~5-10% of video length

**Stage 2: Speech Recognition**
- Input: Audio file
- Process: Whisper-small transcribes English speech to text
- Features: Chunking for long audio, confidence scoring
- Output: Timestamped transcription with segments
- Duration: ~20-30% of video length

**Stage 3: Translation**
- Input: English text
- Process: IndictTrans2 translates to Hindi/Tamil/Telugu
- Features: Context preservation, script conversion
- Output: Translated text in target language
- Duration: ~5-10% of video length

**Stage 4: Text-to-Speech**
- Input: Translated text + timing information
- Process: Indic-TTS generates natural speech
- Features: Timing adjustment, voice synthesis
- Output: Audio file in target language
- Duration: ~30-40% of video length

**Stage 5: Video Merge**
- Input: Original video + new audio
- Process: FFmpeg replaces audio track
- Features: Quality preservation, metadata retention
- Output: Final dubbed video
- Duration: ~10-20% of video length

### 5. Data Layer

#### Redis (Job Queue + Cache)
```
Redis Data Structure:
├── Job Queue: job_queue (List)
├── Job Data: job:{id} (Hash)
├── Job Status: job:{id}:status (String)
├── Model Cache: model:{name}:info (Hash)
└── System Metrics: metrics:* (Various)
```

**Key Features:**
- **Job Persistence**: Jobs survive system restarts
- **Priority Queues**: Support for job prioritization
- **Pub/Sub**: Real-time status updates
- **Caching**: Model metadata and system info
- **Expiration**: Automatic cleanup of old data

#### File System Storage
```
Storage Structure:
├── models/           # AI model files (read-only)
│   ├── whisper/     # Whisper model cache
│   ├── translation/ # IndictTrans2 model files
│   └── tts/         # Indic-TTS model files
├── temp_files/      # Temporary processing files
│   ├── {job_id}_input.mp4
│   ├── {job_id}_audio.wav
│   └── {job_id}_audio_{lang}.wav
└── output_files/    # Final dubbed videos
    └── {job_id}_dubbed_{lang}.mp4
```

**Storage Features:**
- **Automatic Cleanup**: Temp files cleaned after processing
- **Retention Policies**: Configurable output file retention
- **Space Management**: Monitoring and alerts for disk usage
- **Backup Support**: Integration with backup systems

## 🔄 Data Flow

### 1. Video Upload Flow
```mermaid
flowchart TD
    A[User Selects Video] --> B[Frontend Validation]
    B --> C{Valid File?}
    C -->|No| D[Show Error]
    C -->|Yes| E[Upload to Backend]
    E --> F[Backend Validation]
    F --> G{Valid Upload?}
    G -->|No| H[Return Error]
    G -->|Yes| I[Save to Temp Storage]
    I --> J[Create Job in Redis]
    J --> K[Add to Processing Queue]
    K --> L[Return Job ID]
    L --> M[Frontend Shows Progress]
```

### 2. Processing Flow
```mermaid
flowchart TD
    A[Job in Queue] --> B[Background Worker Picks Up]
    B --> C[Update Status: Processing]
    C --> D[Stage 1: Audio Extraction]
    D --> E[Update Progress: 20%]
    E --> F[Stage 2: Speech Recognition]
    F --> G[Update Progress: 40%]
    G --> H[Stage 3: Translation]
    H --> I[Update Progress: 60%]
    I --> J[Stage 4: Text-to-Speech]
    J --> K[Update Progress: 80%]
    K --> L[Stage 5: Video Merge]
    L --> M[Update Progress: 100%]
    M --> N[Save Final Video]
    N --> O[Update Status: Complete]
    O --> P[Cleanup Temp Files]
```

### 3. Status Monitoring Flow
```mermaid
flowchart TD
    A[Frontend Polls Status] --> B[API Gets Job from Redis]
    B --> C{Job Status?}
    C -->|Pending| D[Return Pending]
    C -->|Processing| E[Return Progress %]
    C -->|Complete| F[Return Download Link]
    C -->|Failed| G[Return Error Message]
    D --> H[Frontend Updates UI]
    E --> H
    F --> H
    G --> H
    H --> I[Wait 2 seconds]
    I --> A
```

## 🚀 Scalability Architecture

### Horizontal Scaling
```mermaid
graph TB
    subgraph "Load Balancer"
        LB[Nginx Load Balancer]
    end
    
    subgraph "Frontend Instances"
        FE1[Frontend 1]
        FE2[Frontend 2]
        FE3[Frontend N]
    end
    
    subgraph "Backend Instances"
        BE1[Backend 1]
        BE2[Backend 2]
        BE3[Backend N]
    end
    
    subgraph "Worker Instances"
        W1[Worker 1]
        W2[Worker 2]
        W3[Worker N]
    end
    
    subgraph "Shared Services"
        REDIS[Redis Cluster]
        STORAGE[Shared Storage]
    end
    
    LB --> FE1
    LB --> FE2
    LB --> FE3
    
    FE1 --> BE1
    FE2 --> BE2
    FE3 --> BE3
    
    BE1 --> REDIS
    BE2 --> REDIS
    BE3 --> REDIS
    
    W1 --> REDIS
    W2 --> REDIS
    W3 --> REDIS
    
    W1 --> STORAGE
    W2 --> STORAGE
    W3 --> STORAGE
```

### Scaling Strategies

#### Frontend Scaling
- **CDN Distribution**: Static assets served from CDN
- **Container Replication**: Multiple frontend containers
- **Caching**: Browser and proxy caching strategies

#### Backend Scaling
- **Horizontal Scaling**: Multiple API server instances
- **Load Balancing**: Round-robin or least-connections
- **Database Connection Pooling**: Efficient Redis connections

#### Worker Scaling
- **Queue-based Processing**: Multiple workers consume from queue
- **Resource-based Scaling**: Scale based on CPU/memory usage
- **Job Prioritization**: Critical jobs processed first

#### Storage Scaling
- **Distributed Storage**: Network-attached storage solutions
- **Caching Layers**: Redis for frequently accessed data
- **Backup Strategies**: Automated backup and recovery

## 🔒 Security Architecture

### Security Layers
```mermaid
graph TB
    subgraph "Network Security"
        FW[Firewall]
        SSL[SSL/TLS Termination]
        RATE[Rate Limiting]
    end
    
    subgraph "Application Security"
        AUTH[Authentication]
        VALID[Input Validation]
        CORS[CORS Policy]
    end
    
    subgraph "Data Security"
        ENCRYPT[Data Encryption]
        BACKUP[Secure Backup]
        CLEANUP[Data Cleanup]
    end
    
    FW --> SSL
    SSL --> RATE
    RATE --> AUTH
    AUTH --> VALID
    VALID --> CORS
    CORS --> ENCRYPT
    ENCRYPT --> BACKUP
    BACKUP --> CLEANUP
```

### Security Features

#### Network Security
- **HTTPS Only**: All communication encrypted
- **Firewall Rules**: Restricted port access
- **Rate Limiting**: Protection against abuse
- **DDoS Protection**: Traffic filtering and limiting

#### Application Security
- **Input Validation**: Comprehensive data validation
- **File Type Validation**: Strict file format checking
- **Size Limits**: Protection against large file attacks
- **CORS Policy**: Controlled cross-origin access

#### Data Security
- **Temporary File Cleanup**: Automatic cleanup of sensitive data
- **Access Controls**: File system permissions
- **Audit Logging**: Security event logging
- **Backup Encryption**: Encrypted backup storage

## 📊 Monitoring Architecture

### Monitoring Stack
```mermaid
graph TB
    subgraph "Application Metrics"
        APP[Application Logs]
        HEALTH[Health Checks]
        PERF[Performance Metrics]
    end
    
    subgraph "Infrastructure Metrics"
        SYS[System Metrics]
        DOCKER[Container Metrics]
        NET[Network Metrics]
    end
    
    subgraph "Collection Layer"
        PROM[Prometheus]
        LOGS[Log Aggregation]
    end
    
    subgraph "Visualization Layer"
        GRAF[Grafana Dashboards]
        ALERTS[Alert Manager]
    end
    
    APP --> PROM
    HEALTH --> PROM
    PERF --> PROM
    SYS --> PROM
    DOCKER --> PROM
    NET --> PROM
    
    APP --> LOGS
    
    PROM --> GRAF
    PROM --> ALERTS
    LOGS --> GRAF
```

### Key Metrics

#### Application Metrics
- **Request Rate**: API requests per second
- **Response Time**: Average and percentile response times
- **Error Rate**: HTTP error responses
- **Job Processing Time**: Time per pipeline stage
- **Queue Length**: Number of pending jobs

#### Infrastructure Metrics
- **CPU Usage**: Per container and system-wide
- **Memory Usage**: Application and system memory
- **Disk Usage**: Storage utilization and I/O
- **Network Traffic**: Bandwidth and connection metrics

#### Business Metrics
- **Videos Processed**: Total and per language
- **Success Rate**: Percentage of successful jobs
- **User Activity**: Upload patterns and usage trends
- **Model Performance**: AI model accuracy and speed

## 🔧 Configuration Management

### Environment-based Configuration
```
Configuration Hierarchy:
├── Default Values (Code)
├── Environment Variables
├── Configuration Files
└── Runtime Overrides
```

#### Development Configuration
```yaml
# docker-compose.yml
services:
  backend:
    environment:
      - LOG_LEVEL=DEBUG
      - REDIS_URL=redis://redis:6379
      - MODELS_PATH=/app/models
    volumes:
      - ./backend:/app  # Hot reload
```

#### Production Configuration
```yaml
# docker-compose.prod.yml
services:
  backend:
    environment:
      - LOG_LEVEL=INFO
      - WORKERS=4
      - MAX_CONCURRENT_JOBS=3
    deploy:
      resources:
        limits:
          memory: 8G
          cpus: '4'
```

## 🎯 Performance Characteristics

### Expected Performance
- **Upload Speed**: Limited by network bandwidth
- **Processing Time**: 2-5x video duration (depending on length)
- **Concurrent Jobs**: 3-5 simultaneous processing jobs
- **Memory Usage**: 4-8GB per processing job
- **Storage**: ~3x original video size during processing

### Optimization Strategies
- **Model Caching**: Keep frequently used models in memory
- **Batch Processing**: Process multiple short videos together
- **GPU Acceleration**: Use CUDA for faster AI inference
- **Compression**: Compress intermediate files
- **Parallel Processing**: Process different stages simultaneously

## 📚 Technology Decisions

### Why FastAPI?
- **Performance**: High-performance async framework
- **Type Safety**: Built-in Pydantic validation
- **Documentation**: Automatic OpenAPI/Swagger docs
- **Modern Python**: Full async/await support

### Why React + TypeScript?
- **Developer Experience**: Excellent tooling and debugging
- **Type Safety**: Catch errors at compile time
- **Component Reusability**: Modular UI components
- **Ecosystem**: Rich library ecosystem

### Why Redis?
- **Performance**: In-memory data structure store
- **Persistence**: Optional data persistence
- **Pub/Sub**: Real-time messaging capabilities
- **Simplicity**: Easy to deploy and manage

### Why Docker?
- **Consistency**: Same environment across dev/prod
- **Isolation**: Service isolation and resource management
- **Scalability**: Easy horizontal scaling
- **Deployment**: Simplified deployment process

---

This architecture provides a solid foundation for the Video Dubbing Pipeline, balancing performance, scalability, maintainability, and security. The modular design allows for easy extension and modification as requirements evolve.