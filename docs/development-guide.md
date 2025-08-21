# Development Guide

This guide covers the development workflow, best practices, and conventions for contributing to the Video Dubbing Pipeline project.

## 🚀 Getting Started

### Prerequisites
- **Git** for version control
- **Docker & Docker Compose** (recommended) or local Python/Node.js setup
- **VS Code** or your preferred IDE
- **Basic knowledge** of Python, TypeScript, and React

### Initial Setup
```bash
# Clone the repository
git clone <repository-url>
cd video-dubbing-pipeline

# Start development environment
docker-compose up

# Or follow non-Docker setup
# See docs/non-docker-setup.md
```

## 🏗️ Development Workflow

### 1. Feature Development Process

#### Create a Feature Branch
```bash
# Create and switch to feature branch
git checkout -b feature/your-feature-name

# Or for bug fixes
git checkout -b fix/bug-description
```

#### Development Cycle
```bash
# 1. Make changes
# Edit files in backend/ or frontend/

# 2. Test changes
docker-compose restart backend  # If backend changes
# Frontend auto-reloads

# 3. Run tests
cd backend && pytest
cd frontend && npm test

# 4. Commit changes
git add .
git commit -m "feat: add video upload validation"

# 5. Push and create PR
git push origin feature/your-feature-name
```

### 2. Code Organization

#### Backend Development
```python
# Follow this structure for new features:

# 1. Add data models in app/models/
class NewModel(BaseModel):
    field: str

# 2. Create service in app/services/
class NewService:
    def process(self, data: NewModel) -> Result:
        pass

# 3. Add API endpoint in app/api/endpoints/
@router.post("/new-endpoint")
async def new_endpoint(data: NewModel):
    service = NewService()
    return service.process(data)

# 4. Write tests in tests/
def test_new_service():
    service = NewService()
    result = service.process(test_data)
    assert result.success
```

#### Frontend Development
```tsx
// Follow this structure for new components:

// 1. Create component in src/components/
interface NewComponentProps {
  data: string;
}

function NewComponent({ data }: NewComponentProps) {
  return <div>{data}</div>;
}

// 2. Add custom hook if needed in src/hooks/
function useNewFeature() {
  const [state, setState] = useState();
  return { state, setState };
}

// 3. Add API service in src/services/api/
class NewApiService {
  async getData(): Promise<Data> {
    return apiClient.get('/api/new-endpoint');
  }
}

// 4. Write tests in __tests__/
test('NewComponent renders correctly', () => {
  render(<NewComponent data="test" />);
  expect(screen.getByText('test')).toBeInTheDocument();
});
```

## 🔧 Development Environment

### Backend Development

#### Hot Reload Setup
```bash
# Backend auto-reloads on file changes
docker-compose up

# Or run locally with uvicorn
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### Debug Configuration
```python
# Add to main.py for debugging
import logging
logging.basicConfig(level=logging.DEBUG)

# Or use debugger
import debugpy
debugpy.listen(5678)
debugpy.wait_for_client()
```

#### Environment Variables
```bash
# Edit .env for local development
LOG_LEVEL=DEBUG
REDIS_URL=redis://localhost:6379
MODELS_PATH=./models
```

### Frontend Development

#### Hot Reload Setup
```bash
# Frontend auto-reloads on file changes
cd frontend
npm start

# Or with Docker
docker-compose up frontend
```

#### Debug Configuration
```tsx
// Use React Developer Tools
// Enable Redux DevTools if using Redux
// Use browser debugger with breakpoints

// Add debug logging
console.log('Debug info:', data);
```

#### Environment Variables
```bash
# Edit .env.local for local development
REACT_APP_API_URL=http://localhost:8000
REACT_APP_DEBUG=true
```

## 🧪 Testing Strategy

### Backend Testing

#### Unit Tests
```python
# Test individual functions and classes
def test_audio_extraction():
    service = AudioExtractionService()
    result = service.extract_audio(video_path, audio_path)
    assert result.duration > 0

# Use pytest fixtures
@pytest.fixture
def sample_job():
    return Job(id="test", status="pending")

def test_job_processing(sample_job):
    pipeline = ProcessingPipeline()
    result = pipeline.process_job(sample_job.id)
    assert result is True
```

#### Integration Tests
```python
# Test API endpoints
def test_video_upload():
    with TestClient(app) as client:
        response = client.post(
            "/api/videos/upload",
            files={"file": ("test.mp4", video_content, "video/mp4")},
            data={"target_language": "hindi"}
        )
        assert response.status_code == 200
```

#### Running Tests
```bash
# Run all tests
cd backend
pytest

# Run specific test file
pytest tests/test_processing_pipeline.py

# Run with coverage
pytest --cov=app tests/

# Run tests in Docker
docker-compose exec backend pytest
```

### Frontend Testing

#### Component Tests
```tsx
// Test React components
test('VideoUploadComponent handles file selection', () => {
  render(<VideoUploadComponent />);
  
  const fileInput = screen.getByLabelText(/upload/i);
  const file = new File(['test'], 'test.mp4', { type: 'video/mp4' });
  
  fireEvent.change(fileInput, { target: { files: [file] } });
  
  expect(screen.getByText('test.mp4')).toBeInTheDocument();
});
```

#### Hook Tests
```tsx
// Test custom hooks
test('useVideoUpload handles upload', async () => {
  const { result } = renderHook(() => useVideoUpload());
  
  act(() => {
    result.current.uploadVideo({ file, targetLanguage: 'hindi' });
  });
  
  await waitFor(() => {
    expect(result.current.isSuccess).toBe(true);
  });
});
```

#### Running Tests
```bash
# Run all tests
cd frontend
npm test

# Run tests in watch mode
npm test -- --watch

# Run tests with coverage
npm test -- --coverage

# Run tests in Docker
docker-compose exec frontend npm test
```

## 📝 Code Style and Standards

### Backend Code Style

#### Python Standards
```python
# Use Black for formatting
black .

# Use flake8 for linting
flake8 .

# Use mypy for type checking
mypy app/

# Follow PEP 8 conventions
# Use type hints
def process_video(video_path: str, language: str) -> ProcessingResult:
    """Process video with specified language."""
    pass

# Use docstrings
class VideoProcessor:
    """Handles video processing operations."""
    
    def __init__(self, config: Config) -> None:
        """Initialize processor with configuration."""
        self.config = config
```

#### FastAPI Conventions
```python
# Use dependency injection
def get_job_manager() -> JobManager:
    return JobManager()

@router.post("/jobs")
async def create_job(
    job_data: JobCreate,
    job_manager: JobManager = Depends(get_job_manager)
) -> JobResponse:
    """Create a new processing job."""
    return await job_manager.create_job(job_data)

# Use proper HTTP status codes
from fastapi import status

@router.post("/jobs", status_code=status.HTTP_201_CREATED)
async def create_job(...):
    pass
```

### Frontend Code Style

#### TypeScript Standards
```tsx
// Use Prettier for formatting
npm run format

// Use ESLint for linting
npm run lint

// Define interfaces for props
interface VideoUploadProps {
  onUpload: (file: File) => void;
  maxSize?: number;
}

// Use proper component structure
function VideoUpload({ onUpload, maxSize = 500 }: VideoUploadProps) {
  const [file, setFile] = useState<File | null>(null);
  
  const handleUpload = useCallback((selectedFile: File) => {
    setFile(selectedFile);
    onUpload(selectedFile);
  }, [onUpload]);
  
  return (
    <div>
      {/* Component JSX */}
    </div>
  );
}

export default VideoUpload;
```

#### React Conventions
```tsx
// Use functional components with hooks
// Prefer custom hooks for complex logic
// Use React.memo for performance optimization
// Follow naming conventions: PascalCase for components, camelCase for functions
```

### Git Conventions

#### Commit Messages
```bash
# Use conventional commits format
feat: add video upload validation
fix: resolve memory leak in processing pipeline
docs: update API documentation
test: add integration tests for job management
refactor: improve error handling in services
style: format code with prettier
chore: update dependencies

# Include scope when relevant
feat(backend): add model health monitoring
fix(frontend): resolve upload progress display
```

#### Branch Naming
```bash
# Feature branches
feature/video-upload-validation
feature/model-health-monitoring

# Bug fix branches
fix/memory-leak-processing
fix/upload-progress-display

# Documentation branches
docs/api-documentation
docs/deployment-guide
```

## 🔄 Development Workflow Best Practices

### 1. Before Starting Development

```bash
# Pull latest changes
git checkout main
git pull origin main

# Create feature branch
git checkout -b feature/your-feature

# Ensure development environment is working
docker-compose up
curl http://localhost:8000/health
```

### 2. During Development

```bash
# Make small, focused commits
git add specific-files
git commit -m "feat: add specific functionality"

# Test frequently
pytest  # Backend
npm test  # Frontend

# Keep dependencies updated
pip install -r requirements.txt  # Backend
npm install  # Frontend
```

### 3. Before Submitting PR

```bash
# Run full test suite
cd backend && pytest
cd frontend && npm test

# Check code style
black . && flake8 .  # Backend
npm run lint  # Frontend

# Update documentation if needed
# Test in production-like environment
docker-compose -f docker-compose.prod.yml up
```

## 🚀 Performance Optimization

### Backend Optimization

#### Database Queries
```python
# Use async operations
async def get_jobs() -> List[Job]:
    return await job_repository.get_all()

# Implement caching
from functools import lru_cache

@lru_cache(maxsize=100)
def get_model_info(model_name: str) -> ModelInfo:
    return load_model_info(model_name)
```

#### Memory Management
```python
# Unload models when not needed
def cleanup_models():
    if self.model is not None:
        del self.model
        torch.cuda.empty_cache()

# Use generators for large datasets
def process_large_file(file_path: str):
    for chunk in read_file_chunks(file_path):
        yield process_chunk(chunk)
```

### Frontend Optimization

#### Component Optimization
```tsx
// Use React.memo for expensive components
const ExpensiveComponent = React.memo(({ data }) => {
  return <div>{/* Complex rendering */}</div>;
});

// Use useMemo for expensive calculations
const processedData = useMemo(() => {
  return expensiveCalculation(data);
}, [data]);

// Use useCallback for event handlers
const handleClick = useCallback((id: string) => {
  onItemClick(id);
}, [onItemClick]);
```

#### Bundle Optimization
```tsx
// Use code splitting
const LazyComponent = React.lazy(() => import('./LazyComponent'));

// Optimize imports
import { specific } from 'library';  // Instead of import * as library

// Use dynamic imports for large libraries
const heavyLibrary = await import('heavy-library');
```

## 🔒 Security Best Practices

### Backend Security

```python
# Input validation
from pydantic import BaseModel, validator

class VideoUpload(BaseModel):
    filename: str
    
    @validator('filename')
    def validate_filename(cls, v):
        if not v.endswith(('.mp4', '.avi', '.mov')):
            raise ValueError('Invalid file format')
        return v

# File upload security
def validate_file(file: UploadFile):
    # Check file size
    if file.size > MAX_FILE_SIZE:
        raise HTTPException(400, "File too large")
    
    # Check file type
    if not file.content_type.startswith('video/'):
        raise HTTPException(400, "Invalid file type")
```

### Frontend Security

```tsx
// Input sanitization
import DOMPurify from 'dompurify';

const sanitizedHtml = DOMPurify.sanitize(userInput);

// Secure API calls
const apiClient = axios.create({
  baseURL: process.env.REACT_APP_API_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});
```

## 📊 Monitoring and Debugging

### Development Monitoring

```python
# Add logging
import logging

logger = logging.getLogger(__name__)

def process_video(video_path: str):
    logger.info(f"Processing video: {video_path}")
    try:
        result = do_processing(video_path)
        logger.info(f"Processing completed: {result}")
        return result
    except Exception as e:
        logger.error(f"Processing failed: {e}")
        raise
```

### Performance Monitoring

```tsx
// Frontend performance monitoring
useEffect(() => {
  const startTime = performance.now();
  
  return () => {
    const endTime = performance.now();
    console.log(`Component rendered in ${endTime - startTime}ms`);
  };
}, []);
```

## 🤝 Collaboration Guidelines

### Code Reviews

#### What to Look For
- **Functionality**: Does the code work as expected?
- **Style**: Does it follow project conventions?
- **Performance**: Are there any performance issues?
- **Security**: Are there any security vulnerabilities?
- **Tests**: Are there adequate tests?
- **Documentation**: Is the code well-documented?

#### Review Checklist
```markdown
- [ ] Code follows style guidelines
- [ ] All tests pass
- [ ] No security vulnerabilities
- [ ] Performance is acceptable
- [ ] Documentation is updated
- [ ] Breaking changes are documented
```

### Communication

- **Use descriptive commit messages**
- **Comment complex code sections**
- **Update documentation for API changes**
- **Discuss major changes before implementation**
- **Be respectful in code reviews**

## 📚 Learning Resources

### Backend Development
- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **Python Type Hints**: https://docs.python.org/3/library/typing.html
- **Pytest Documentation**: https://docs.pytest.org/
- **Redis Documentation**: https://redis.io/documentation

### Frontend Development
- **React Documentation**: https://react.dev/
- **TypeScript Handbook**: https://www.typescriptlang.org/docs/
- **Material-UI Documentation**: https://mui.com/
- **React Query Documentation**: https://tanstack.com/query/latest

### AI/ML Development
- **Whisper Documentation**: https://github.com/openai/whisper
- **Transformers Documentation**: https://huggingface.co/docs/transformers
- **PyTorch Documentation**: https://pytorch.org/docs/

## 🎯 Next Steps

Now that you understand the development workflow:

1. **Set up your development environment** - Follow [Quick Start Guide](./quick-start.md)
2. **Understand the codebase** - Read [File Structure Guide](./file-structure.md)
3. **Start contributing** - Check [Contributing Guide](./contributing.md)
4. **Debug issues** - Use [Debugging Guide](./debugging-guide.md)

---

**Happy Developing! 🚀** Remember that good development practices take time to develop. Start with small changes, write tests, and don't hesitate to ask for help when needed!