"""Unit tests for setup_manager module."""

import pytest

from libraries.bitbucket_setup import BitbucketManager
from libraries.jira_setup import JiraManager


class TestSetupManager:
    """Test cases for AutomationSetup class."""

    @pytest.fixture
    def mock_bitwarden(self):
        """Mock BitwardenCredentialManager."""
        with patch("libraries.setup_manager.BitwardenCredentialManager") as mock:
            instance = MagicMock()
            instance.get_bitwarden_credentials.return_value = {
                "Jira": {
                    "server": "https://test.atlassian.net",
                    "username": "test@example.com",
                    "api_token": "test_token",
                }
            }
            mock.return_value = instance
            yield instance

    @pytest.fixture
    def mock_jira_manager(self):
        """Mock JiraManager."""
        with patch("libraries.setup_manager.JiraManager") as mock:
            instance = MagicMock()
            instance.create_issue.return_value = "TEST-123"
            instance.add_comment.return_value = True
            instance.update_issue.return_value = True
            mock.return_value = instance
            yield instance

    @pytest.fixture
    def setup_manager(self, mock_bitwarden, mock_jira_manager):
        """Create SetupManager instance with mocks."""
        with patch("libraries.setup_manager.log_build_info"):
            with patch("libraries.setup_manager.setup_output_directory"):
                with patch("pathlib.Path.mkdir"):
                    setup = SetupManager()
                    setup.bitwarden = mock_bitwarden
                    if setup.jira_manager:
                        setup.jira_manager = mock_jira_manager
                    return setup

    def test_initialization(self, setup_manager):
        """Test SetupManager initialization."""
        assert setup_manager is not None
        assert setup_manager.bitwarden is not None

    def test_setup_jira_success(self, setup_manager, mock_jira_manager):
        """Test successful Jira setup."""
        setup_manager.jira_manager = None
        result = setup_manager.setup_jira()
        assert result is True
        assert setup_manager.jira_manager is not None

    def test_setup_jira_no_credentials(self, setup_manager):
        """Test Jira setup without credentials."""
        setup_manager.credentials = {}
        result = setup_manager.setup_jira()
        assert result is False

    def test_setup_bitbucket_success(self, setup_manager):
        """Test successful Bitbucket setup."""
        with patch.object(
            setup_manager.bitwarden,
            "get_bitbucket_credentials",
            return_value={"username": "test_user", "app_password": "test_pass"},
        ):
            with patch("libraries.setup_manager.BitbucketManager") as mock_bitbucket:
                mock_instance = MagicMock()
                mock_bitbucket.return_value = mock_instance
                result = setup_manager.setup_bitbucket()
                assert result is True
                assert setup_manager.bitbucket_manager is not None

    def test_setup_bitbucket_no_credentials(self, setup_manager):
        """Test Bitbucket setup without credentials."""
        with patch.object(setup_manager.bitwarden, "get_bitbucket_credentials", return_value=None):
            result = setup_manager.setup_bitbucket()
            assert result is False

    def test_create_jira_issue_success(self, setup_manager, mock_jira_manager):
        """Test successful Jira issue creation."""
        setup_manager.jira_manager = mock_jira_manager
        issue_key = setup_manager.create_jira_issue()
        assert issue_key == "TEST-123"
        assert setup_manager.jira_issue_key == "TEST-123"
        mock_jira_manager.create_issue.assert_called_once()

    def test_create_jira_issue_no_manager(self, setup_manager):
        """Test Jira issue creation when manager is not available."""
        setup_manager.jira_manager = None
        issue_key = setup_manager.create_jira_issue()
        assert issue_key is None

    def test_update_jira_issue_status(self, setup_manager, mock_jira_manager):
        """Test updating Jira issue status."""
        setup_manager.jira_manager = mock_jira_manager
        setup_manager.jira_issue_key = "TEST-123"
        setup_manager.update_jira_issue_status("Done", "Test comment")
        mock_jira_manager.add_comment.assert_called_once_with("TEST-123", "Test comment")
        mock_jira_manager.update_issue.assert_called_once()

    def test_handle_error_with_existing_issue(self, setup_manager, mock_jira_manager):
        """Test error handling with existing Jira issue."""
        setup_manager.jira_manager = mock_jira_manager
        setup_manager.jira_issue_key = "TEST-123"
        error = ValueError("Test error")
        setup_manager.handle_error(error)
        mock_jira_manager.add_comment.assert_called_once()
        mock_jira_manager.update_issue.assert_called_once()
