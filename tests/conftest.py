"""Pytest configuration and fixtures."""
import pytest
import logging
from pathlib import Path
from datetime import datetime

# Configure logging for tests
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(f"test_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
        logging.StreamHandler()
    ]
)


@pytest.fixture(scope="session")
def test_session_info():
    """Provide test session information."""
    return {
        "start_time": datetime.now(),
        "platform": "Windows/Linux/MacOS",
    }


@pytest.fixture(scope="session")
def output_directories():
    """Ensure output directories exist."""
    dirs = {
        "output_images": Path("output/output_images"),
        "json_results": Path("output/json_results"),
        "test_reports": Path("output/test_reports"),
    }
    for dir_path in dirs.values():
        dir_path.mkdir(parents=True, exist_ok=True)
    return dirs


@pytest.fixture
def cleanup_test_files():
    """Clean up test files after each test."""
    yield
    # Cleanup logic here if needed


def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
    config.addinivalue_line(
        "markers", "performance: mark test as a performance test"
    )


def pytest_collection_modifyitems(config, items):
    """Modify test collection."""
    for item in items:
        # Add markers based on test names
        if "integration" in item.nodeid:
            item.add_marker(pytest.mark.integration)
        elif "unit" in item.nodeid or "Test" in item.nodeid:
            item.add_marker(pytest.mark.unit)
