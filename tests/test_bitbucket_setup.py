"""Unit tests for bitbucket_setup module."""

import pytest
import requests

from libraries.bitbucket_setup import BitbucketManager


class TestBitbucketManager:
    """Test cases for BitbucketManager class."""

    @pytest.fixture
    def bitbucket_manager(self):
        """Create BitbucketManager instance."""
        return BitbucketManager(workspace="test-workspace", username="test_user", app_password="test_password")

    def test_initialization(self, bitbucket_manager):
        """Test BitbucketManager initialization."""
        assert bitbucket_manager.workspace == "test-workspace"
        assert bitbucket_manager.username == "test_user"
        assert bitbucket_manager.app_password == "test_password"
        assert "test-workspace" in bitbucket_manager.base_url

    def test_get_headers(self, bitbucket_manager):
        """Test header generation."""
        headers = bitbucket_manager._get_headers()
        assert "Authorization" in headers
        assert "Content-Type" in headers
        assert "Accept" in headers
        assert headers["Content-Type"] == "application/json"

    @patch("libraries.bitbucket_setup.requests.get")
    def test_get_repositories_single(self, mock_get, bitbucket_manager):
        """Test getting single repository."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"name": "test-repo"}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        repos = bitbucket_manager.get_repositories("test-repo")
        assert len(repos) == 1
        assert repos[0]["name"] == "test-repo"

    @patch("libraries.bitbucket_setup.requests.get")
    def test_get_repositories_all(self, mock_get, bitbucket_manager):
        """Test getting all repositories."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"values": [{"name": "repo1"}, {"name": "repo2"}]}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        repos = bitbucket_manager.get_repositories()
        assert len(repos) == 2

    @patch("libraries.bitbucket_setup.requests.get")
    def test_get_repositories_error(self, mock_get, bitbucket_manager):
        """Test repository retrieval error."""
        mock_get.side_effect = requests.exceptions.RequestException("Error")
        repos = bitbucket_manager.get_repositories()
        assert repos == []

    @patch("libraries.bitbucket_setup.requests.post")
    def test_trigger_pipeline_success(self, mock_post, bitbucket_manager):
        """Test successful pipeline trigger."""
        mock_response = MagicMock()
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        result = bitbucket_manager.trigger_pipeline("test-repo", "main")
        assert result is True
        mock_post.assert_called_once()

    @patch("libraries.bitbucket_setup.requests.post")
    def test_trigger_pipeline_with_variables(self, mock_post, bitbucket_manager):
        """Test pipeline trigger with custom variables."""
        mock_response = MagicMock()
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        variables = {"ENV": "production"}
        result = bitbucket_manager.trigger_pipeline("test-repo", "main", variables)
        assert result is True
        call_args = mock_post.call_args
        assert "variables" in call_args[1]["json"]

    @patch("libraries.bitbucket_setup.requests.post")
    def test_trigger_pipeline_error(self, mock_post, bitbucket_manager):
        """Test pipeline trigger error."""
        mock_post.side_effect = requests.exceptions.RequestException("Error")
        result = bitbucket_manager.trigger_pipeline("test-repo", "main")
        assert result is False

    @patch("libraries.bitbucket_setup.requests.get")
    def test_get_pipeline_status_single(self, mock_get, bitbucket_manager):
        """Test getting single pipeline status."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"state": {"name": "COMPLETED"}}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        status = bitbucket_manager.get_pipeline_status("test-repo", "pipeline-uuid")
        assert status is not None
        assert status["state"]["name"] == "COMPLETED"

    @patch("libraries.bitbucket_setup.requests.get")
    def test_get_pipeline_status_latest(self, mock_get, bitbucket_manager):
        """Test getting latest pipeline status."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"values": [{"state": {"name": "IN_PROGRESS"}}]}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        status = bitbucket_manager.get_pipeline_status("test-repo")
        assert status is not None

    @patch("libraries.bitbucket_setup.requests.get")
    def test_get_pipeline_status_error(self, mock_get, bitbucket_manager):
        """Test pipeline status retrieval error."""
        mock_get.side_effect = requests.exceptions.RequestException("Error")
        status = bitbucket_manager.get_pipeline_status("test-repo")
        assert status is None

    @patch("libraries.bitbucket_setup.requests.post")
    def test_create_deployment_success(self, mock_post, bitbucket_manager):
        """Test successful deployment creation."""
        mock_response = MagicMock()
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        result = bitbucket_manager.create_deployment("test-repo", "production", "v1.0.0")
        assert result is True

    @patch("libraries.bitbucket_setup.requests.post")
    def test_create_deployment_error(self, mock_post, bitbucket_manager):
        """Test deployment creation error."""
        mock_post.side_effect = requests.exceptions.RequestException("Error")
        result = bitbucket_manager.create_deployment("test-repo", "production", "v1.0.0")
        assert result is False

    @patch("libraries.bitbucket_setup.requests.get")
    def test_get_workspace_info_success(self, mock_get, bitbucket_manager):
        """Test successful workspace info retrieval."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"name": "test-workspace", "slug": "test-workspace"}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        info = bitbucket_manager.get_workspace_info()
        assert info is not None
        assert info["name"] == "test-workspace"

    @patch("libraries.bitbucket_setup.requests.get")
    def test_get_workspace_info_error(self, mock_get, bitbucket_manager):
        """Test workspace info retrieval error."""
        mock_get.side_effect = requests.exceptions.RequestException("Error")
        info = bitbucket_manager.get_workspace_info()
        assert info is None
