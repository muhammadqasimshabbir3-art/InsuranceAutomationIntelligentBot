"""Setup manager for Jira and Bitbucket integration."""

import os
from datetime import datetime
from pathlib import Path
from typing import Optional

from constants.config_constants import ConfigConstants
from libraries.bitbucket_setup import BitbucketManager
from libraries.bitwarden_credential import BitwardenCredentialManagement
from libraries.config import CONFIG
from libraries.jira_setup import JiraManager
from libraries.logging_file import log_build_info, logger
from libraries.utils import setup_output_directory


class SetupManager:
    """Manages setup for Jira and Bitbucket integrations."""

    def __init__(self):
        """Initialize setup manager."""
        self.jira_manager: Optional[JiraManager] = None
        self.bitbucket_manager: Optional[BitbucketManager] = None
        self.jira_issue_key: Optional[str] = None

        # Initialize credentials with fallback handling
        bitwarden = BitwardenCredentialManagement()
        self.all_items = bitwarden.get_credential("bitbucket_credentials")

        # Extract username and password with safe fallback
        self.input = type("Input", (), {})()
        if self.all_items:
            self.input.email = self.all_items.get("username")
            self.input.email_password = self.all_items.get("password")
        else:
            # Fallback to environment variables or config
            self.input.email = None
            self.input.email_password = None
            logger.warning(
                "Bitbucket credentials not found in Bitwarden/Vault, will use environment variables or config"
            )

        self._setup_directories()
        self._log_startup_info()

    def _setup_directories(self) -> None:
        """Create necessary directories if they don't exist."""
        try:
            setup_output_directory()
            temp_dir = Path(CONFIG.DIRECTORIES.TEMP)
            temp_dir.mkdir(parents=True, exist_ok=True)
            logger.info("Directories setup completed")
        except Exception as e:
            logger.error(f"Error setting up directories: {str(e)}")

    def _log_startup_info(self) -> None:
        """Log startup information."""
        logger.info("=" * 60)
        logger.info("Inhuman Insurance Robot - Starting")
        logger.info("=" * 60)
        logger.info(f"Environment: {'Robocorp' if CONFIG.IS_ROBOCORP else 'Local'}")
        if CONFIG.BITBUCKET_WORKSPACE:
            logger.info(f"Bitbucket Workspace: {CONFIG.BITBUCKET_WORKSPACE}")
        try:
            log_build_info()
        except Exception as e:
            logger.warning(f"Failed to log build info: {e}")

    def setup_jira(self) -> bool:
        """
        Setup Jira integration.

        Returns:
            bool: True if Jira setup successful, False otherwise
        """
        try:
            jira_credential = getattr(self, "credentials", {}).get("Jira", {})

            jira_server = jira_credential.get("server", "") or CONFIG.JIRA_SERVER or os.getenv("JIRA_SERVER", "")
            jira_username = (
                jira_credential.get("username", "") or CONFIG.JIRA_USERNAME or os.getenv("JIRA_USERNAME", "")
            )
            jira_api_token = (
                jira_credential.get("api_token", "") or CONFIG.JIRA_API_TOKEN or os.getenv("JIRA_API_TOKEN", "")
            )

            if jira_server and jira_username and jira_api_token:
                self.jira_manager = JiraManager(server=jira_server, username=jira_username, api_token=jira_api_token)
                logger.info("Jira manager initialized successfully")
                return True
            else:
                logger.warning("Jira credentials not available, skipping Jira setup")
                return False
        except Exception as e:
            logger.warning(f"Failed to setup Jira: {str(e)}. Continuing without Jira integration.")
            return False

    def setup_bitbucket(self) -> bool:
        """
        Setup Bitbucket integration using credentials already fetched in __init__.

        Returns:
            bool: True if Bitbucket setup successful, False otherwise
        """
        try:
            workspace = CONFIG.BITBUCKET_WORKSPACE or os.getenv("BITBUCKET_WORKSPACE", "")
            username = self.input.email or CONFIG.BITBUCKET_USERNAME or os.getenv("BITBUCKET_USERNAME", "")
            app_password = (
                self.input.email_password or CONFIG.BITBUCKET_APP_PASSWORD or os.getenv("BITBUCKET_APP_PASSWORD", "")
            )

            if workspace and username and app_password:
                self.bitbucket_manager = BitbucketManager(
                    workspace=workspace, username=username, app_password=app_password
                )
                logger.info("Bitbucket manager initialized successfully")
                return True
            else:
                logger.warning("Bitbucket credentials not available, skipping Bitbucket setup")
                return False
        except Exception as e:
            logger.warning(f"Failed to setup Bitbucket: {str(e)}. Continuing without Bitbucket integration.")
            return False

    def create_jira_issue(self) -> Optional[str]:
        """
        Create a Jira issue for tracking this automation run.

        Returns:
            str: Issue key if created successfully, None otherwise
        """
        if not self.jira_manager:
            return None

        try:
            project_key = CONFIG.JIRA_PROJECT_KEY or os.getenv(
                "JIRA_PROJECT_KEY", ConfigConstants.DEFAULT_JIRA_PROJECT_KEY
            )
            summary = f"Inhuman Insurance Robot Run - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            description = f"""
Automation Run Details:
- Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- Environment: {'Robocorp' if CONFIG.IS_ROBOCORP else 'Local'}
- Bot: Inhuman Insurance Robot

This issue tracks the automation execution and any errors encountered.
            """.strip()

            issue_key = self.jira_manager.create_issue(
                project_key=project_key,
                summary=summary,
                description=description,
                issue_type=ConfigConstants.JIRA_ISSUE_TYPE_TASK,
                labels=ConfigConstants.JIRA_LABELS_AUTOMATION,
            )
            if issue_key:
                logger.info(f"Created Jira issue for tracking: {issue_key}")
                self.jira_issue_key = issue_key
                return issue_key
        except Exception as e:
            logger.warning(f"Failed to create Jira issue: {str(e)}")
        return None

    def update_jira_issue_status(self, status: str, comment: str = "") -> None:
        """
        Update Jira issue with status and comment.

        Args:
            status: Status to update
            comment: Optional comment to add
        """
        if not self.jira_manager or not self.jira_issue_key:
            return

        try:
            if comment:
                self.jira_manager.add_comment(self.jira_issue_key, comment)
            self.jira_manager.update_issue(self.jira_issue_key, status=status)
        except Exception as e:
            logger.warning(f"Failed to update Jira issue: {str(e)}")

    def handle_error(self, error: Exception) -> None:
        """
        Handle errors and create/update Jira issues.

        Args:
            error: Exception that occurred
        """
        error_type = type(error).__name__
        error_message = str(error)

        logger.error(f"Error occurred: {error_type} - {error_message}")

        if not self.jira_issue_key and self.jira_manager:
            self.jira_issue_key = self.create_jira_issue()

        if self.jira_issue_key and self.jira_manager:
            error_comment = f"""
Error Details:
- Error Type: {error_type}
- Error Message: {error_message}
- Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """.strip()
            self.jira_manager.add_comment(self.jira_issue_key, error_comment)
            self.jira_manager.update_issue(
                self.jira_issue_key,
                status=ConfigConstants.JIRA_STATUS_IN_PROGRESS,
                labels=ConfigConstants.JIRA_LABELS_ERROR,
            )
