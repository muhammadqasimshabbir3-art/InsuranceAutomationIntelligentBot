"""Unit tests for sharepoint module."""

from unittest.mock import MagicMock, patch

import pytest

from libraries.sharepoint import SharePointManager


class TestSharePointManager:
    """Test cases for SharePointManager class."""

    @pytest.fixture
    def sharepoint_manager(self):
        """Create SharePointManager instance."""
        return SharePointManager(
            site_url="https://test.sharepoint.com",
            username="test@example.com",
            password="test_password",
            relative_url="/sites/test",
        )

    def test_initialization(self, sharepoint_manager):
        """Test SharePointManager initialization."""
        assert sharepoint_manager.site_url == "https://test.sharepoint.com"
        assert sharepoint_manager.username == "test@example.com"
        assert sharepoint_manager.password == "test_password"
        assert sharepoint_manager.relative_url == "/sites/test"
        assert sharepoint_manager.ctx is None

    @patch("libraries.sharepoint.AuthenticationContext")
    def test_authenticate_success(self, mock_auth_context, sharepoint_manager):
        """Test successful authentication."""
        mock_auth = MagicMock()
        mock_auth.acquire_token_for_user.return_value = True
        mock_auth_context.return_value = mock_auth
        with patch("libraries.sharepoint.ClientContext"):
            result = sharepoint_manager.authenticate()
            assert result is True
            assert sharepoint_manager.ctx is not None

    @patch("libraries.sharepoint.AuthenticationContext")
    def test_authenticate_failure(self, mock_auth_context, sharepoint_manager):
        """Test authentication failure."""
        mock_auth = MagicMock()
        mock_auth.acquire_token_for_user.return_value = False
        mock_auth_context.return_value = mock_auth
        result = sharepoint_manager.authenticate()
        assert result is False

    @patch("libraries.sharepoint.AuthenticationContext")
    def test_authenticate_exception(self, mock_auth_context, sharepoint_manager):
        """Test authentication exception."""
        mock_auth_context.side_effect = Exception("Auth error")
        result = sharepoint_manager.authenticate()
        assert result is False

    @patch("builtins.open", create=True)
    @patch("libraries.sharepoint.ClientContext")
    def test_upload_file_success(self, mock_client, mock_open, sharepoint_manager):
        """Test successful file upload."""
        # Setup authentication
        sharepoint_manager.ctx = MagicMock()
        mock_folder = MagicMock()
        mock_file = MagicMock()
        sharepoint_manager.ctx.web.get_folder_by_server_relative_url.return_value = mock_folder
        mock_folder.upload_file.return_value = mock_file
        mock_file.execute_query.return_value = None

        mock_open.return_value.__enter__.return_value = b"file content"
        result = sharepoint_manager.upload_file(
            local_file_path="test.txt", remote_folder_path="/sites/test/Documents", remote_file_name="uploaded.txt"
        )
        assert result is True

    def test_upload_file_not_authenticated(self, sharepoint_manager):
        """Test file upload without authentication."""
        with patch.object(sharepoint_manager, "authenticate", return_value=False):
            result = sharepoint_manager.upload_file("test.txt", "/folder")
            assert result is False

    def test_upload_file_not_found(self, sharepoint_manager):
        """Test file upload with non-existent file."""
        sharepoint_manager.ctx = MagicMock()
        with patch("os.path.exists", return_value=False):
            result = sharepoint_manager.upload_file("nonexistent.txt", "/folder")
            assert result is False

    @patch.object(SharePointManager, "upload_file")
    def test_upload_report(self, mock_upload, sharepoint_manager):
        """Test report upload."""
        mock_upload.return_value = True
        result = sharepoint_manager.upload_report("report.pdf", "Reports")
        assert result is True
        mock_upload.assert_called_once()

    @patch("libraries.sharepoint.ClientContext")
    def test_create_folder_success(self, mock_client, sharepoint_manager):
        """Test successful folder creation."""
        sharepoint_manager.ctx = MagicMock()
        mock_parent = MagicMock()
        mock_new_folder = MagicMock()
        sharepoint_manager.ctx.web.get_folder_by_server_relative_url.return_value = mock_parent
        mock_parent.folders.add.return_value = mock_new_folder
        mock_new_folder.execute_query.return_value = None

        result = sharepoint_manager.create_folder("/sites/test/Documents/NewFolder")
        assert result is True

    def test_create_folder_not_authenticated(self, sharepoint_manager):
        """Test folder creation without authentication."""
        with patch.object(sharepoint_manager, "authenticate", return_value=False):
            result = sharepoint_manager.create_folder("/folder")
            assert result is False

    @patch("libraries.sharepoint.ClientContext")
    def test_list_files_success(self, mock_client, sharepoint_manager):
        """Test successful file listing."""
        sharepoint_manager.ctx = MagicMock()
        mock_folder = MagicMock()
        mock_file1 = MagicMock()
        mock_file1.properties = {"Name": "file1.txt", "Length": 1024, "TimeLastModified": "2024-01-01"}
        mock_file2 = MagicMock()
        mock_file2.properties = {"Name": "file2.txt", "Length": 2048, "TimeLastModified": "2024-01-02"}
        mock_folder.files = [mock_file1, mock_file2]
        sharepoint_manager.ctx.web.get_folder_by_server_relative_url.return_value = mock_folder
        sharepoint_manager.ctx.load.return_value = None
        sharepoint_manager.ctx.execute_query.return_value = None

        files = sharepoint_manager.list_files("/sites/test/Documents")
        assert len(files) == 2
        assert files[0]["name"] == "file1.txt"
        assert files[1]["name"] == "file2.txt"

    def test_list_files_not_authenticated(self, sharepoint_manager):
        """Test file listing without authentication."""
        with patch.object(sharepoint_manager, "authenticate", return_value=False):
            files = sharepoint_manager.list_files("/folder")
            assert files == []

    @patch("libraries.sharepoint.ClientContext")
    def test_list_files_exception(self, mock_client, sharepoint_manager):
        """Test file listing exception."""
        sharepoint_manager.ctx = MagicMock()
        sharepoint_manager.ctx.web.get_folder_by_server_relative_url.side_effect = Exception("Error")
        files = sharepoint_manager.list_files("/folder")
        assert files == []
