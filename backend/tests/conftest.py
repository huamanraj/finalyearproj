import pytest
import tempfile
import os
from pathlib import Path

@pytest.fixture(scope="session")
def test_data_dir():
    """Create a temporary directory for test data"""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield Path(tmp_dir)

@pytest.fixture
def sample_video_content():
    """Sample video file content for testing"""
    # This is fake content - in real tests you might use actual video files
    return b'\x00\x00\x00\x20ftypmp41\x00\x00\x00\x00mp41isom\x00\x00\x00\x08free'

@pytest.fixture
def sample_audio_content():
    """Sample audio file content for testing"""
    # This is fake WAV header content
    return b'RIFF\x24\x08\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x02\x00\x22\x56\x00\x00'

@pytest.fixture
def mock_models_dir(test_data_dir):
    """Create mock models directory structure"""
    models_dir = test_data_dir / "models"
    models_dir.mkdir()
    
    # Create model subdirectories
    (models_dir / "whisper").mkdir()
    (models_dir / "translation").mkdir()
    (models_dir / "tts").mkdir()
    
    return models_dir

@pytest.fixture
def mock_temp_files_dir(test_data_dir):
    """Create mock temporary files directory"""
    temp_dir = test_data_dir / "temp_files"
    temp_dir.mkdir()
    return temp_dir

@pytest.fixture
def mock_output_files_dir(test_data_dir):
    """Create mock output files directory"""
    output_dir = test_data_dir / "output_files"
    output_dir.mkdir()
    return output_dir

@pytest.fixture(autouse=True)
def setup_test_environment(monkeypatch, mock_models_dir, mock_temp_files_dir, mock_output_files_dir):
    """Set up test environment variables"""
    monkeypatch.setenv("MODELS_PATH", str(mock_models_dir))
    monkeypatch.setenv("TEMP_FILES_PATH", str(mock_temp_files_dir))
    monkeypatch.setenv("OUTPUT_FILES_PATH", str(mock_output_files_dir))
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/1")  # Use test database