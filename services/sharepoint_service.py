"""Service for SharePoint operations."""

from pathlib import Path
from typing import Optional

from constants.config_constants import ConfigConstants
from libraries.bitwarden_credential import BitwardenCredentialManagement
from libraries.logging_file import logger
from libraries.sharepoint import SharePointManager


class SharePointService:
    """Service for handling SharePoint operations."""

    def __init__(self):
        """Initialize SharePoint service."""
        self.sharepoint_manager: Optional[SharePointManager] = None
        self.bitwarden = BitwardenCredentialManagement()
        self._initialize_sharepoint()

    def _initialize_sharepoint(self) -> bool:
        """
        Initialize SharePoint connection.

        Returns:
            bool: True if initialization successful, False otherwise
        """
        try:
            credentials = self.bitwarden.get_credential("SharePoint")

            if not credentials:
                logger.warning("SharePoint credentials not found, skipping SharePoint setup")
                return False

            site_url = credentials.get("site_url") or credentials.get("url") or ""
            username = credentials.get("username") or credentials.get("user") or ""
            password = credentials.get("password") or ""
            relative_url = credentials.get("relative_url") or ""

            if site_url and username and password:
                self.sharepoint_manager = SharePointManager(
                    site_url=site_url, username=username, password=password, relative_url=relative_url
                )
                logger.info("SharePoint service initialized successfully")
                return True
            else:
                logger.warning("Incomplete SharePoint credentials, skipping SharePoint setup")
                return False
        except Exception as e:
            logger.warning(f"Failed to initialize SharePoint: {str(e)}. Continuing without SharePoint integration.")
            return False

    def upload_output_file(self, file_path: Path, remote_folder: str = None) -> bool:
        """
        Upload output file to SharePoint.

        Args:
            file_path: Path to file to upload
            remote_folder: Remote folder path (defaults to Reports folder)

        Returns:
            bool: True if upload successful, False otherwise
        """
        if not self.sharepoint_manager:
            logger.warning("SharePoint manager not initialized, skipping upload")
            return False

        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            return False

        try:
            if remote_folder is None:
                remote_folder = ConfigConstants.DEFAULT_REPORT_FOLDER

            result = self.sharepoint_manager.upload_report(report_file_path=str(file_path), report_folder=remote_folder)

            if result:
                logger.info(f"Successfully uploaded {file_path.name} to SharePoint folder: {remote_folder}")
            else:
                logger.error(f"Failed to upload {file_path.name} to SharePoint")

            return result
        except Exception as e:
            logger.error(f"Error uploading file to SharePoint: {str(e)}")
            return False

    def upload_multiple_files(self, file_paths: list[Path], remote_folder: str = None) -> dict:
        """
        Upload multiple files to SharePoint.

        Args:
            file_paths: List of file paths to upload
            remote_folder: Remote folder path (defaults to Reports folder)

        Returns:
            dict: Dictionary with upload results for each file
        """
        results = {}
        for file_path in file_paths:
            results[file_path.name] = self.upload_output_file(file_path, remote_folder)
        return results

    def is_available(self) -> bool:
        """
        Check if SharePoint service is available.

        Returns:
            bool: True if SharePoint is initialized, False otherwise
        """
        return self.sharepoint_manager is not None
