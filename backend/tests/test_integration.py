import pytest
import asyncio
import tempfile
import os
from pathlib import Path
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch

from main import app
from app.services.processing_pipeline import ProcessingPipeline
from app.services.job_manager import JobManager
from app.services.file_manager import FileManager
from app.models.job import TargetLanguage, JobStatus

client = TestClient(app)

@pytest.fixture
def sample_video_file():
    """Create a sample video file for testing"""
    with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as tmp:
        # Write some fake video content
        tmp.write(b'fake video content for testing')
        return tmp.name

@pytest.fixture
def mock_pipeline():
    """Mock the processing pipeline"""
    with patch('app.services.background_tasks.ProcessingPipeline') as mock:
        pipeline_instance = Mock()
        pipeline_instance.process_job = Mock(return_value=True)
        mock.return_value = pipeline_instance
        yield pipeline_instance

class TestVideoUploadIntegration:
    """Test video upload and job creation integration"""
    
    def test_upload_video_success(self, sample_video_file):
        """Test successful video upload"""
        with open(sample_video_file, 'rb') as f:
            response = client.post(
                "/api/videos/upload",
                files={"file": ("test_video.mp4", f, "video/mp4")},
                data={"target_language": "hindi"}
            )
        
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert data["status"] == "pending"
        assert data["target_language"] == "hindi"
        
        # Cleanup
        os.unlink(sample_video_file)
    
    def test_upload_video_invalid_format(self):
        """Test upload with invalid file format"""
        with tempfile.NamedTemporaryFile(suffix='.txt') as tmp:
            tmp.write(b'not a video file')
            tmp.seek(0)
            
            response = client.post(
                "/api/videos/upload",
                files={"file": ("test.txt", tmp, "text/plain")},
                data={"target_language": "hindi"}
            )
        
        assert response.status_code == 400
        assert "not supported" in response.json()["detail"].lower()
    
    def test_upload_video_missing_language(self, sample_video_file):
        """Test upload without target language"""
        with open(sample_video_file, 'rb') as f:
            response = client.post(
                "/api/videos/upload",
                files={"file": ("test_video.mp4", f, "video/mp4")}
            )
        
        assert response.status_code == 422  # Validation error
        
        # Cleanup
        os.unlink(sample_video_file)

class TestJobStatusIntegration:
    """Test job status and management integration"""
    
    @patch('app.services.job_manager.JobManager')
    def test_get_job_status_success(self, mock_job_manager):
        """Test getting job status"""
        # Mock job manager
        mock_job = Mock()
        mock_job.id = "test-job-123"
        mock_job.status = JobStatus.PROCESSING
        mock_job.target_language = TargetLanguage.HINDI
        mock_job.progress_percentage = 50.0
        mock_job.current_stage = "speech_recognition"
        mock_job.created_at = "2023-01-01T00:00:00"
        mock_job.completed_at = None
        mock_job.error_message = None
        mock_job.output_file_path = None
        
        mock_manager_instance = Mock()
        mock_manager_instance.get_job = Mock(return_value=mock_job)
        mock_job_manager.return_value = mock_manager_instance
        
        response = client.get("/api/jobs/test-job-123/status")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == "test-job-123"
        assert data["status"] == "processing"
        assert data["progress_percentage"] == 50.0
    
    @patch('app.services.job_manager.JobManager')
    def test_get_job_status_not_found(self, mock_job_manager):
        """Test getting status for non-existent job"""
        mock_manager_instance = Mock()
        mock_manager_instance.get_job = Mock(return_value=None)
        mock_job_manager.return_value = mock_manager_instance
        
        response = client.get("/api/jobs/non-existent/status")
        
        assert response.status_code == 404

class TestModelHealthIntegration:
    """Test model health and management integration"""
    
    @patch('app.services.model_manager.ModelManager')
    def test_model_health_check(self, mock_model_manager):
        """Test model health check endpoint"""
        mock_health_data = {
            "timestamp": "2023-01-01T00:00:00",
            "overall_health_score": 0.95,
            "system_resources": {
                "cpu_percent": 45.0,
                "memory_percent": 60.0,
                "memory_available_gb": 8.0,
                "gpu_available": True,
                "gpu_memory_used_mb": 2048.0,
                "gpu_memory_total_mb": 8192.0,
                "disk_space_gb": 50.0
            },
            "model_health": {},
            "issues": [],
            "recommendations": []
        }
        
        mock_manager_instance = Mock()
        mock_manager_instance.perform_health_check = Mock(return_value=mock_health_data)
        mock_model_manager.return_value = mock_manager_instance
        
        response = client.post("/api/models/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["overall_health_score"] == 0.95
        assert "system_resources" in data
    
    @patch('app.services.model_manager.ModelManager')
    def test_load_model_success(self, mock_model_manager):
        """Test successful model loading"""
        mock_manager_instance = Mock()
        mock_manager_instance.load_model = Mock(return_value=True)
        mock_model_manager.return_value = mock_manager_instance
        
        response = client.post("/api/models/load/whisper-small")
        
        assert response.status_code == 200
        data = response.json()
        assert "loaded successfully" in data["message"]
    
    @patch('app.services.model_manager.ModelManager')
    def test_load_model_failure(self, mock_model_manager):
        """Test model loading failure"""
        mock_manager_instance = Mock()
        mock_manager_instance.load_model = Mock(return_value=False)
        mock_manager_instance.get_model_health = Mock(return_value=Mock(error_message="Model not found"))
        mock_model_manager.return_value = mock_model_instance
        
        response = client.post("/api/models/load/non-existent-model")
        
        assert response.status_code == 500

class TestEndToEndWorkflow:
    """Test complete end-to-end workflow"""
    
    @patch('app.services.background_tasks.ProcessingPipeline')
    @patch('app.services.job_manager.JobManager')
    @patch('app.services.file_manager.FileManager')
    def test_complete_dubbing_workflow(
        self, 
        mock_file_manager, 
        mock_job_manager, 
        mock_pipeline,
        sample_video_file
    ):
        """Test complete video dubbing workflow"""
        # Setup mocks
        mock_file_instance = Mock()
        mock_file_instance.validate_video_file = Mock()
        mock_file_instance.save_uploaded_file = Mock(return_value="/fake/path/video.mp4")
        mock_file_manager.return_value = mock_file_instance
        
        mock_job = Mock()
        mock_job.id = "test-job-123"
        mock_job.status = JobStatus.PENDING
        mock_job.target_language = TargetLanguage.HINDI
        mock_job.progress_percentage = 0.0
        mock_job.created_at = "2023-01-01T00:00:00"
        mock_job.completed_at = None
        mock_job.error_message = None
        mock_job.output_file_path = None
        
        mock_job_instance = Mock()
        mock_job_instance.create_job = Mock(return_value=mock_job)
        mock_job_instance.get_job = Mock(return_value=mock_job)
        mock_job_manager.return_value = mock_job_instance
        
        mock_pipeline_instance = Mock()
        mock_pipeline_instance.process_job = Mock(return_value=True)
        mock_pipeline.return_value = mock_pipeline_instance
        
        # Step 1: Upload video
        with open(sample_video_file, 'rb') as f:
            upload_response = client.post(
                "/api/videos/upload",
                files={"file": ("test_video.mp4", f, "video/mp4")},
                data={"target_language": "hindi"}
            )
        
        assert upload_response.status_code == 200
        job_data = upload_response.json()
        job_id = job_data["id"]
        
        # Step 2: Check initial job status
        status_response = client.get(f"/api/jobs/{job_id}/status")
        assert status_response.status_code == 200
        
        # Step 3: Simulate processing completion
        mock_job.status = JobStatus.COMPLETED
        mock_job.progress_percentage = 100.0
        mock_job.completed_at = "2023-01-01T01:00:00"
        mock_job.output_file_path = "/fake/output/dubbed_video.mp4"
        
        # Step 4: Check completed status
        final_status_response = client.get(f"/api/jobs/{job_id}/status")
        assert final_status_response.status_code == 200
        final_data = final_status_response.json()
        assert final_data["status"] == "completed"
        assert final_data["progress_percentage"] == 100.0
        
        # Cleanup
        os.unlink(sample_video_file)

class TestErrorHandling:
    """Test error handling in integration scenarios"""
    
    def test_api_error_responses(self):
        """Test API error response formats"""
        # Test 404 error
        response = client.get("/api/jobs/non-existent/status")
        assert response.status_code == 404
        assert "detail" in response.json()
        
        # Test validation error
        response = client.post("/api/videos/upload")
        assert response.status_code == 422
        assert "detail" in response.json()
    
    @patch('app.services.model_manager.ModelManager')
    def test_service_error_handling(self, mock_model_manager):
        """Test service-level error handling"""
        # Mock service to raise exception
        mock_manager_instance = Mock()
        mock_manager_instance.perform_health_check = Mock(side_effect=Exception("Service error"))
        mock_model_manager.return_value = mock_manager_instance
        
        response = client.post("/api/models/health")
        
        # Should handle the exception gracefully
        assert response.status_code == 500

class TestPerformance:
    """Test performance characteristics"""
    
    def test_api_response_times(self):
        """Test API response times are reasonable"""
        import time
        
        start_time = time.time()
        response = client.get("/health")
        end_time = time.time()
        
        assert response.status_code == 200
        assert (end_time - start_time) < 1.0  # Should respond within 1 second
    
    @patch('app.services.job_manager.JobManager')
    def test_concurrent_requests(self, mock_job_manager):
        """Test handling of concurrent requests"""
        import threading
        
        mock_job = Mock()
        mock_job.id = "test-job"
        mock_job.status = JobStatus.PROCESSING
        
        mock_manager_instance = Mock()
        mock_manager_instance.get_job = Mock(return_value=mock_job)
        mock_job_manager.return_value = mock_manager_instance
        
        results = []
        
        def make_request():
            response = client.get("/api/jobs/test-job/status")
            results.append(response.status_code)
        
        # Create multiple threads
        threads = []
        for _ in range(10):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        # All requests should succeed
        assert all(status == 200 for status in results)
        assert len(results) == 10