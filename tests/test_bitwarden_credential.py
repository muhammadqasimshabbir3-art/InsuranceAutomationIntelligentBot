"""Unit tests for bitwarden_credential module."""

import json
import os

import pytest

from libraries.bitwarden_credential import BitwardenCredentialManager


class TestBitwardenCredentialManager:
    """Test cases for BitwardenCredentialManager class."""

    @pytest.fixture
    def mock_env(self):
        """Mock environment variables."""
        with patch.dict(
            os.environ,
            {
                "BITWARDEN_PASSWORD": "test_password",
                "BITBUCKET_USERNAME": "test_user",
                "BITBUCKET_APP_PASSWORD": "test_app_pass",
            },
        ):
            yield

    @pytest.fixture
    def credential_manager(self, mock_env):
        """Create BitwardenCredentialManager instance."""
        with patch("subprocess.run") as mock_run:
            # Mock successful unlock
            mock_status = MagicMock()
            mock_status.stdout = json.dumps({"status": "unlocked", "session": "test_session"})
            mock_run.return_value = mock_status
            manager = BitwardenCredentialManager()
            return manager

    def test_detect_robocorp_environment_false(self, mock_env):
        """Test Robocorp environment detection (False)."""
        with patch.dict(os.environ, {}, clear=True):
            manager = BitwardenCredentialManager()
            assert manager.is_robocorp is False

    def test_detect_robocorp_environment_true(self):
        """Test Robocorp environment detection (True)."""
        with patch.dict(os.environ, {"RPA_SECRET_MANAGER": "Robocorp.Vault.FileSecrets"}):
            manager = BitwardenCredentialManager()
            assert manager.is_robocorp is True

    def test_unlock_bitwarden_already_unlocked(self, mock_env):
        """Test Bitwarden unlock when already unlocked."""
        with patch("subprocess.run") as mock_run:
            mock_status = MagicMock()
            mock_status.stdout = json.dumps({"status": "unlocked", "session": "test_session"})
            mock_run.return_value = mock_status
            manager = BitwardenCredentialManager()
            assert manager.bw_session == "test_session"

    def test_unlock_bitwarden_success(self, mock_env):
        """Test successful Bitwarden unlock."""
        with patch("subprocess.run") as mock_run:
            # First call: status check (locked)
            mock_status_locked = MagicMock()
            mock_status_locked.stdout = json.dumps({"status": "locked"})
            # Second call: unlock
            mock_unlock = MagicMock()
            mock_unlock.stdout = "test_session_token"
            mock_run.side_effect = [mock_status_locked, mock_unlock]
            manager = BitwardenCredentialManager()
            assert manager.bw_session == "test_session_token"

    def test_unlock_bitwarden_no_password(self):
        """Test Bitwarden unlock without password."""
        with patch.dict(os.environ, {}, clear=True):
            with patch("subprocess.run") as mock_run:
                mock_status = MagicMock()
                mock_status.stdout = json.dumps({"status": "locked"})
                mock_run.return_value = mock_status
                manager = BitwardenCredentialManager()
                assert manager.bw_session is None

    def test_unlock_bitwarden_cli_not_found(self, mock_env):
        """Test Bitwarden unlock when CLI not found."""
        with patch("subprocess.run", side_effect=FileNotFoundError()):
            manager = BitwardenCredentialManager()
            assert manager.bw_session is None

    def test_get_from_robocorp_vault_success(self):
        """Test getting credential from Robocorp Vault."""
        with patch.dict(os.environ, {"RPA_SECRET_MANAGER": "Robocorp.Vault.FileSecrets"}):
            with patch("libraries.bitwarden_credential.Vault") as mock_vault:
                mock_vault_instance = MagicMock()
                mock_vault_instance.get_secret.return_value = {"username": "test_user", "password": "test_pass"}
                mock_vault.return_value = mock_vault_instance
                manager = BitwardenCredentialManager()
                credential = manager._get_from_robocorp_vault("TestItem")
                assert credential is not None
                assert credential["username"] == "test_user"

    def test_get_from_bitwarden_success(self, mock_env):
        """Test getting credential from Bitwarden."""
        with patch("subprocess.run") as mock_run:
            # Mock unlock
            mock_status = MagicMock()
            mock_status.stdout = json.dumps({"status": "unlocked", "session": "test_session"})
            # Mock list items
            mock_list = MagicMock()
            mock_list.stdout = json.dumps(
                [
                    {
                        "login": {"username": "test_user", "password": "test_pass"},
                        "fields": [{"name": "server", "value": "https://test.com"}],
                    }
                ]
            )
            mock_run.side_effect = [mock_status, mock_list]
            manager = BitwardenCredentialManager()
            credential = manager._get_from_bitwarden("TestItem")
            assert credential is not None
            assert credential["username"] == "test_user"
            assert credential["password"] == "test_pass"
            assert credential["server"] == "https://test.com"

    def test_get_from_bitwarden_not_found(self, mock_env):
        """Test getting credential from Bitwarden when not found."""
        with patch("subprocess.run") as mock_run:
            mock_status = MagicMock()
            mock_status.stdout = json.dumps({"status": "unlocked", "session": "test_session"})
            mock_list = MagicMock()
            mock_list.stdout = json.dumps([])
            mock_run.side_effect = [mock_status, mock_list]
            manager = BitwardenCredentialManager()
            credential = manager._get_from_bitwarden("NonExistent")
            assert credential is None

    def test_get_from_environment_success(self):
        """Test getting credential from environment variables."""
        with patch.dict(os.environ, {"TESTITEM_USERNAME": "env_user", "TESTITEM_PASSWORD": "env_pass"}):
            manager = BitwardenCredentialManager()
            credential = manager._get_from_environment("TestItem")
            assert credential is not None
            assert credential["username"] == "env_user"
            assert credential["password"] == "env_pass"

    def test_get_credential_robocorp(self):
        """Test getting credential in Robocorp environment."""
        with patch.dict(os.environ, {"RPA_SECRET_MANAGER": "Robocorp.Vault.FileSecrets"}):
            with patch("libraries.bitwarden_credential.Vault") as mock_vault:
                mock_vault_instance = MagicMock()
                mock_vault_instance.get_secret.return_value = {"username": "vault_user", "password": "vault_pass"}
                mock_vault.return_value = mock_vault_instance
                manager = BitwardenCredentialManager()
                credential = manager.get_credential("TestItem")
                assert credential is not None
                assert credential["username"] == "vault_user"

    def test_get_credential_bitwarden(self, mock_env):
        """Test getting credential from Bitwarden."""
        with patch("subprocess.run") as mock_run:
            mock_status = MagicMock()
            mock_status.stdout = json.dumps({"status": "unlocked", "session": "test_session"})
            mock_list = MagicMock()
            mock_list.stdout = json.dumps([{"login": {"username": "bw_user", "password": "bw_pass"}}])
            mock_run.side_effect = [mock_status, mock_list]
            manager = BitwardenCredentialManager()
            credential = manager.get_credential("TestItem")
            assert credential is not None
            assert credential["username"] == "bw_user"

    def test_get_bitwarden_credentials(self, mock_env):
        """Test getting multiple credentials."""
        with patch("subprocess.run") as mock_run:
            mock_status = MagicMock()
            mock_status.stdout = json.dumps({"status": "unlocked", "session": "test_session"})
            mock_list = MagicMock()
            mock_list.stdout = json.dumps([{"login": {"username": "test_user", "password": "test_pass"}}])
            mock_run.side_effect = [mock_status, mock_list, mock_list]
            manager = BitwardenCredentialManager()
            credentials = manager.get_bitwarden_credentials(["SharePoint", "Jira"])
            assert "SharePoint" in credentials
            assert "Jira" in credentials

    def test_get_bitwarden_credentials_skip_bitbucket(self, mock_env):
        """Test that Bitbucket credentials are skipped."""
        with patch("subprocess.run") as mock_run:
            mock_status = MagicMock()
            mock_status.stdout = json.dumps({"status": "unlocked", "session": "test_session"})
            mock_run.return_value = mock_status
            manager = BitwardenCredentialManager()
            credentials = manager.get_bitwarden_credentials(["Bitbucket", "Jira"])
            assert "Bitbucket" not in credentials

    def test_get_bitbucket_credentials_success(self, mock_env):
        """Test getting Bitbucket credentials from environment."""
        manager = BitwardenCredentialManager()
        credentials = manager.get_bitbucket_credentials()
        assert credentials is not None
        assert credentials["username"] == "test_user"
        assert credentials["app_password"] == "test_app_pass"

    def test_get_bitbucket_credentials_missing(self):
        """Test getting Bitbucket credentials when missing."""
        with patch.dict(os.environ, {}, clear=True):
            manager = BitwardenCredentialManager()
            credentials = manager.get_bitbucket_credentials()
            assert credentials is None
