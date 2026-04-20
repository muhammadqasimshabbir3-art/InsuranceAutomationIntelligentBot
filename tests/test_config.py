"""Unit tests for config module."""

import os
from pathlib import Path
from unittest.mock import patch

from libraries.config import CONFIG, Configuration


class TestConfiguration:
    """Test cases for Configuration class."""

    def test_config_initialization(self):
        """Test Configuration initialization."""
        assert CONFIG is not None
        assert isinstance(CONFIG, Configuration)
        assert CONFIG.logger_file_path == "app.log"

    def test_is_robocorp_detection(self):
        """Test Robocorp environment detection."""
        with patch.dict(os.environ, {"RPA_SECRET_MANAGER": "Robocorp.Vault.FileSecrets"}):
            config = Configuration()
            assert config.IS_ROBOCORP is True

    def test_is_robocorp_false(self):
        """Test Robocorp environment detection (False)."""
        with patch.dict(os.environ, {}, clear=True):
            with patch("os.path.exists", return_value=False):
                config = Configuration()
                assert config.IS_ROBOCORP is False

    def test_bitbucket_credentials_from_env(self):
        """Test Bitbucket credentials from environment."""
        with patch.dict(
            os.environ,
            {
                "BITBUCKET_WORKSPACE": "test-workspace",
                "BITBUCKET_USERNAME": "test_user",
                "BITBUCKET_APP_PASSWORD": "test_pass",
                "BITBUCKET_REPO_SLUG": "test-repo",
            },
        ):
            config = Configuration()
            assert config.BITBUCKET_WORKSPACE == "test-workspace"
            assert config.BITBUCKET_USERNAME == "test_user"
            assert config.BITBUCKET_APP_PASSWORD == "test_pass"
            assert config.BITBUCKET_REPO_SLUG == "test-repo"

    def test_jira_config_from_env(self):
        """Test Jira configuration from environment."""
        with patch.dict(
            os.environ,
            {
                "JIRA_SERVER": "https://test.atlassian.net",
                "JIRA_USERNAME": "test@example.com",
                "JIRA_API_TOKEN": "test_token",
                "JIRA_PROJECT_KEY": "TEST",
            },
        ):
            config = Configuration()
            assert config.JIRA_SERVER == "https://test.atlassian.net"
            assert config.JIRA_USERNAME == "test@example.com"
            assert config.JIRA_API_TOKEN == "test_token"
            assert config.JIRA_PROJECT_KEY == "TEST"

    def test_jira_project_key_default(self):
        """Test Jira project key default value."""
        with patch.dict(os.environ, {}, clear=True):
            config = Configuration()
            assert config.JIRA_PROJECT_KEY == "AUTO"

    def test_directories_robocorp(self):
        """Test directory configuration in Robocorp environment."""
        with patch.dict(
            os.environ, {"RPA_SECRET_MANAGER": "Robocorp.Vault.FileSecrets", "ROBOT_ARTIFACTS": "/tmp/robocorp-test"}
        ):
            config = Configuration()
            assert str(config.DIRECTORIES.BASE) == "/tmp/robocorp-test"
            assert config.DIRECTORIES.TEMP == Path("/tmp/robocorp-test/temp")
            assert config.DIRECTORIES.OUTPUT == Path("/tmp/robocorp-test/output")
            assert config.DIRECTORIES.TRAFFIC_JSON == Path("/tmp/robocorp-test/output/traffic.json")

    def test_directories_local(self):
        """Test directory configuration in local environment."""
        with patch.dict(os.environ, {}, clear=True):
            with patch("os.path.exists", return_value=False):
                with patch("pathlib.Path.cwd", return_value=Path("/test/current")):
                    config = Configuration()
                    assert config.DIRECTORIES.BASE == Path("/test/current")
                    assert config.DIRECTORIES.TEMP == Path("/test/current/temp")
                    assert config.DIRECTORIES.OUTPUT == Path("/test/current/output")

    def test_credentials_groups(self):
        """Test credentials groups configuration."""
        config = Configuration()
        assert "SharePoint" in config.CredentialsGroups.items_list
        assert "Jira" in config.CredentialsGroups.items_list
