# File Structure Guide

This guide explains the complete file structure of the Video Dubbing Pipeline project. Understanding this structure is essential for new developers to navigate and contribute to the codebase effectively.

## 📁 Project Root Structure

```
video-dubbing-pipeline/
├── 📁 backend/                 # FastAPI backend application
├── 📁 frontend/                # React frontend application
├── 📁 docs/                    # Documentation files
├── 📁 scripts/                 # Deployment and utility scripts
├── 📁 monitoring/              # Prometheus/Grafana configuration
├── 📁 redis/                   # Redis configuration
├── 📁 nginx/                   # Nginx configuration (production)
├── 📄 docker-compose.yml       # Development environment
├── 📄 docker-compose.prod.yml  # Production environment
├── 📄 .env.example             # Environment variables template
├── 📄 .env.production          # Production environment template
├── 📄 .gitignore               # Git ignore rules
├── 📄 README.md                # Main project readme
└── 📄 README-DEPLOYMENT.md     # Production deployment guide
```

## 🔧 Backend Structure (`/backend`)

The backend is a FastAPI application with a clean, modular architecture:

```
backend/
├── 📁 app/                     # Main application package
│   ├── 📁 api/                 # API layer
│   │   ├── 📁 endpoints/       # API endpoint definitions
│   │   │   ├── 📄 __init__.py
│   │   │   ├── 📄 videos.py    # Video upload endpoints
│   │   │   ├── 📄 jobs.py      # Job management endpoints
│   │   │   └── 📄 models.py    # Model management endpoints
│   │   ├── 📄 __init__.py
│   │   └── 📄 routes.py        # API router configuration
│   ├── 📁 core/                # Core configuration and utilities
│   │   ├── 📄 __init__.py
│   │   ├── 📄 config.py        # Application configuration
│   │   └── 📄 exceptions.py    # Custom exception classes
│   ├── 📁 models/              # Data models (Pydantic)
│   │   ├── 📄 __init__.py
│   │   └── 📄 job.py           # Job-related data models
│   └── 📁 services/            # Business logic services
│       ├── 📄 __init__.py
│       ├── 📄 audio_extraction.py      # FFmpeg audio extraction
│       ├── 📄 background_tasks.py      # Background job processing
│       ├── 📄 file_manager.py          # File operations
│       ├── 📄 job_manager.py           # Job queue management
│       ├── 📄 model_manager.py         # AI model management
│       ├── 📄 processing_pipeline.py   # Main processing pipeline
│       ├── 📄 speech_recognition.py    # Whisper integration
│       ├── 📄 text_to_speech.py        # Indic-TTS integration
│       ├── 📄 translation.py           # IndictTrans2 integration
│       └── 📄 video_merge.py           # FFmpeg video merging
├── 📁 tests/                   # Backend tests
│   ├── 📄 __init__.py
│   ├── 📄 conftest.py          # Test configuration
│   ├── 📄 test_integration.py  # Integration tests
│   ├── 📄 test_audio_extraction.py
│   ├── 📄 test_file_manager.py
│   ├── 📄 test_job_manager.py
│   ├── 📄 test_model_manager.py
│   ├── 📄 test_processing_pipeline.py
│   ├── 📄 test_speech_recognition.py
│   ├── 📄 test_text_to_speech.py
│   ├── 📄 test_translation.py
│   └── 📄 test_video_merge.py
├── 📄 main.py                  # FastAPI application entry point
├── 📄 requirements.txt         # Python dependencies
├── 📄 Dockerfile              # Development Docker image
└── 📄 Dockerfile.prod         # Production Docker image
```

### Key Backend Files Explained

#### `main.py` - Application Entry Point
```python
# FastAPI application setup, middleware configuration, and route inclusion
from fastapi import FastAPI
from app.api.routes import api_router

app = FastAPI(title="Video Dubbing Pipeline API")
app.include_router(api_router, prefix="/api")
```

#### `app/core/config.py` - Configuration Management
```python
# Centralized configuration using Pydantic settings
class Settings(BaseSettings):
    MODELS_PATH: str = "./models"
    REDIS_URL: str = "redis://localhost:6379"
    # ... other settings
```

#### `app/services/processing_pipeline.py` - Main Processing Logic
```python
# Orchestrates the 5-stage AI pipeline:
# 1. Audio Extraction → 2. Speech Recognition → 3. Translation → 4. TTS → 5. Video Merge
class ProcessingPipeline:
    async def process_job(self, job_id: str) -> bool:
        # Complete pipeline implementation
```

#### `app/api/endpoints/` - REST API Endpoints
- **`videos.py`**: Video upload and validation
- **`jobs.py`**: Job status, download, and management
- **`models.py`**: AI model health and management

## 🎨 Frontend Structure (`/frontend`)

The frontend is a modern React application with TypeScript:

```
frontend/
├── 📁 public/                  # Static assets
│   ├── 📄 index.html           # HTML template
│   ├── 📄 favicon.ico          # Favicon
│   └── 📄 manifest.json        # PWA manifest
├── 📁 src/                     # Source code
│   ├── 📁 components/          # React components
│   │   ├── 📁 Common/          # Shared components
│   │   │   ├── 📄 ErrorBoundary.tsx    # Error handling
│   │   │   ├── 📄 LoadingSpinner.tsx   # Loading indicator
│   │   │   ├── 📄 Toast.tsx            # Notification system
│   │   │   └── 📄 ErrorRetry.tsx       # Error retry component
│   │   ├── 📁 Jobs/            # Job-related components
│   │   │   ├── 📄 JobsList.tsx         # Job list display
│   │   │   └── 📄 JobCard.tsx          # Individual job card
│   │   ├── 📁 Layout/          # Layout components
│   │   │   └── 📄 Layout.tsx           # Main app layout
│   │   ├── 📁 Models/          # Model management components
│   │   │   └── 📄 ModelStatus.tsx      # Model status display
│   │   ├── 📁 Processing/      # Processing components
│   │   │   └── 📄 ProcessingProgress.tsx # Progress tracking
│   │   ├── 📁 Results/         # Results components
│   │   │   └── 📄 ResultsPanel.tsx     # Download results
│   │   ├── 📁 VideoUpload/     # Upload components
│   │   │   ├── 📄 VideoUploadComponent.tsx # Main upload UI
│   │   │   ├── 📄 LanguageSelector.tsx     # Language selection
│   │   │   └── 📁 __tests__/           # Component tests
│   │   └── 📄 index.ts         # Component exports
│   ├── 📁 contexts/            # React contexts
│   │   └── 📄 AppContext.tsx   # Global application state
│   ├── 📁 hooks/               # Custom React hooks
│   │   ├── 📄 index.ts         # Hook exports
│   │   ├── 📄 useJobs.ts       # Job management hooks
│   │   ├── 📄 useModels.ts     # Model management hooks
│   │   ├── 📄 useVideoUpload.ts # Upload functionality hooks
│   │   └── 📄 useErrorHandler.ts # Error handling hooks
│   ├── 📁 pages/               # Page components
│   │   ├── 📄 HomePage.tsx     # Landing page
│   │   ├── 📄 JobsPage.tsx     # Jobs management page
│   │   └── 📄 ModelsPage.tsx   # Model management page
│   ├── 📁 services/            # API and utility services
│   │   ├── 📁 api/             # API integration
│   │   │   ├── 📄 apiClient.ts     # HTTP client
│   │   │   ├── 📄 videoService.ts  # Video API calls
│   │   │   ├── 📄 jobService.ts    # Job API calls
│   │   │   ├── 📄 modelService.ts  # Model API calls
│   │   │   └── 📄 index.ts         # API exports
│   │   ├── 📁 utils/           # Utility functions
│   │   │   ├── 📄 fileUtils.ts     # File handling utilities
│   │   │   └── 📄 formatUtils.ts   # Formatting utilities
│   │   └── 📄 index.ts         # Service exports
│   ├── 📁 types/               # TypeScript type definitions
│   │   └── 📄 index.ts         # Type exports
│   ├── 📄 App.tsx              # Main App component
│   ├── 📄 index.tsx            # React entry point
│   └── 📄 setupTests.ts        # Test setup configuration
├── 📄 package.json             # Node.js dependencies and scripts
├── 📄 tsconfig.json            # TypeScript configuration
├── 📄 Dockerfile              # Development Docker image
├── 📄 Dockerfile.prod         # Production Docker image
└── 📄 nginx.conf               # Nginx configuration for production
```

### Key Frontend Files Explained

#### `src/App.tsx` - Main Application Component
```tsx
// Root component with routing, theming, and global providers
function App() {
  return (
    <ErrorBoundary>
      <QueryClientProvider client={queryClient}>
        <ThemeProvider theme={theme}>
          <ToastProvider>
            <AppProvider>
              <Router>
                {/* Routes and Layout */}
              </Router>
            </AppProvider>
          </ToastProvider>
        </ThemeProvider>
      </QueryClientProvider>
    </ErrorBoundary>
  );
}
```

#### `src/contexts/AppContext.tsx` - Global State Management
```tsx
// Global application state using React Context and useReducer
interface AppState {
  jobs: Job[];
  currentJob: Job | null;
  isUploading: boolean;
  // ... other state
}
```

#### `src/services/api/apiClient.ts` - HTTP Client
```tsx
// Axios-based HTTP client with interceptors for error handling
class ApiClient {
  async get<T>(url: string): Promise<T>
  async post<T>(url: string, data?: any): Promise<T>
  async uploadFile<T>(url: string, formData: FormData): Promise<T>
  // ... other methods
}
```

## 📚 Documentation Structure (`/docs`)

```
docs/
├── 📄 README.md                # Documentation index
├── 📄 quick-start.md           # Quick setup guide
├── 📄 installation.md          # Detailed installation
├── 📄 non-docker-setup.md      # Non-Docker setup (this file)
├── 📄 file-structure.md        # File structure guide (this file)
├── 📄 development-guide.md     # Development workflow
├── 📄 debugging-guide.md       # Debugging and troubleshooting
├── 📄 architecture.md          # System architecture
├── 📄 api-documentation.md     # API reference
├── 📄 ai-models.md             # AI models guide
├── 📄 docker-guide.md          # Docker usage
├── 📄 monitoring.md            # Monitoring and metrics
├── 📄 testing.md               # Testing guide
├── 📄 contributing.md          # Contribution guidelines
└── 📄 code-style.md            # Coding standards
```

## 🛠️ Scripts Structure (`/scripts`)

```
scripts/
├── 📄 deploy.sh                # Production deployment script
├── 📄 setup-models.sh          # AI models download script
├── 📄 backup.sh                # Backup script
└── 📄 restore.sh               # Restore script (if created)
```

### Script Purposes

#### `deploy.sh` - Production Deployment
```bash
# Automated production deployment with health checks
./scripts/deploy.sh production
```

#### `setup-models.sh` - AI Models Setup
```bash
# Downloads and configures all required AI models
./scripts/setup-models.sh
```

#### `backup.sh` - System Backup
```bash
# Creates comprehensive backup of data and configuration
./scripts/backup.sh
```

## 🔧 Configuration Files

### Docker Configuration
- **`docker-compose.yml`**: Development environment with hot reload
- **`docker-compose.prod.yml`**: Production environment with optimization
- **`Dockerfile`**: Development Docker images
- **`Dockerfile.prod`**: Production Docker images with security hardening

### Environment Configuration
- **`.env.example`**: Template for environment variables
- **`.env.production`**: Production environment template
- **Local `.env`**: Your local configuration (not in git)

### Service Configuration
- **`redis/redis.conf`**: Redis server configuration
- **`frontend/nginx.conf`**: Nginx reverse proxy configuration
- **`monitoring/prometheus.yml`**: Prometheus metrics configuration

## 🧪 Testing Structure

### Backend Tests (`/backend/tests`)
```
tests/
├── 📄 conftest.py              # Pytest configuration and fixtures
├── 📄 test_integration.py      # End-to-end integration tests
├── 📄 test_*.py                # Unit tests for each service
└── 📁 fixtures/                # Test data and fixtures
```

### Frontend Tests (`/frontend/src/**/__tests__`)
```
src/
├── components/
│   └── VideoUpload/
│       └── __tests__/
│           └── VideoUploadComponent.test.tsx
└── __tests__/
    └── integration.test.tsx    # Integration tests
```

## 🎯 Key Concepts for New Developers

### 1. **Separation of Concerns**
- **Backend**: API, business logic, AI processing
- **Frontend**: User interface, state management, API calls
- **Services**: Modular, testable business logic components

### 2. **Data Flow**
```
User Upload → API Endpoint → Job Queue → Processing Pipeline → AI Models → Result Storage → Download
```

### 3. **State Management**
- **Backend**: Redis for job state, in-memory for processing
- **Frontend**: React Context for global state, React Query for server state

### 4. **Error Handling**
- **Backend**: Custom exceptions with proper HTTP status codes
- **Frontend**: Error boundaries, toast notifications, retry mechanisms

### 5. **Testing Strategy**
- **Unit Tests**: Individual functions and components
- **Integration Tests**: API endpoints and component interactions
- **End-to-End Tests**: Complete user workflows

## 🚀 Getting Started with the Codebase

### For Backend Development
1. Start with `main.py` to understand the application setup
2. Explore `app/api/endpoints/` to see the API structure
3. Study `app/services/processing_pipeline.py` for the main logic
4. Look at `app/models/job.py` for data structures

### For Frontend Development
1. Start with `src/App.tsx` to understand the application structure
2. Explore `src/pages/` to see the main user interfaces
3. Study `src/components/VideoUpload/` for the core functionality
4. Look at `src/services/api/` for backend integration

### For Full-Stack Development
1. Understand the API contract in `backend/app/api/endpoints/`
2. See how the frontend consumes APIs in `frontend/src/services/api/`
3. Study the data models in both `backend/app/models/` and `frontend/src/types/`
4. Follow a complete user flow from upload to download

## 📖 Next Steps

Now that you understand the file structure:

1. **Set up your development environment** - [Development Guide](./development-guide.md)
2. **Learn the system architecture** - [Architecture Guide](./architecture.md)
3. **Start debugging and testing** - [Debugging Guide](./debugging-guide.md)
4. **Understand the AI models** - [AI Models Guide](./ai-models.md)

---

**Happy Coding! 🎉** This file structure is designed to be intuitive and scalable. Each component has a clear responsibility, making it easy to find, understand, and modify code.