"""Pytest configuration and fixtures."""

import sys
from pathlib import Path

import pytest

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


@pytest.fixture
def mock_config():
    """Mock configuration for testing."""
    with patch("libraries.config.CONFIG") as mock:
        mock.IS_ROBOCORP = False
        mock.DIRECTORIES = MagicMock()
        mock.DIRECTORIES.OUTPUT = Path("output")
        mock.DIRECTORIES.TEMP = Path("temp")
        mock.DIRECTORIES.TRAFFIC_JSON = Path("output/traffic.json")
        mock.BITBUCKET_WORKSPACE = ""
        mock.BITBUCKET_USERNAME = ""
        mock.BITBUCKET_APP_PASSWORD = ""
        mock.JIRA_SERVER = ""
        mock.JIRA_USERNAME = ""
        mock.JIRA_API_TOKEN = ""
        mock.JIRA_PROJECT_KEY = "AUTO"
        mock.CredentialsGroups = MagicMock()
        mock.CredentialsGroups.items_list = ["SharePoint", "Jira"]
        yield mock


@pytest.fixture
def mock_logger():
    """Mock logger for testing."""
    with patch("libraries.logging_file.logger") as mock:
        yield mock


@pytest.fixture
def sample_traffic_data():
    """Sample traffic data for testing."""
    return {
        "value": [
            {"SpatialDim": "USA", "TimeDim": "2020", "NumericValue": 4.5, "Dim1": "BTSX"},
            {"SpatialDim": "USA", "TimeDim": "2019", "NumericValue": 4.2, "Dim1": "BTSX"},
            {"SpatialDim": "CAN", "TimeDim": "2020", "NumericValue": 3.8, "Dim1": "BTSX"},
        ]
    }
