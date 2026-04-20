"""Configuration management for Inhuman Insurance Robot."""

import os
from pathlib import Path


class Configuration:
    """Configuration class for the robot."""

    logger_file_path = "app.log"

    # Environment detection
    IS_ROBOCORP = (
        os.getenv("RPA_SECRET_MANAGER") == "Robocorp.Vault.FileSecrets"
        or os.getenv("RC_ENVIRONMENT") is not None
        or os.path.exists("/tmp/robocorp-temp")
    )

    # Bitbucket credentials from environment
    BITBUCKET_WORKSPACE = os.getenv("BITBUCKET_WORKSPACE", "")
    BITBUCKET_USERNAME = os.getenv("BITBUCKET_USERNAME", "")
    BITBUCKET_APP_PASSWORD = os.getenv("BITBUCKET_APP_PASSWORD", "")
    BITBUCKET_REPO_SLUG = os.getenv("BITBUCKET_REPO_SLUG", "")

    # Jira configuration from environment (fallback if not in Bitwarden)
    JIRA_SERVER = os.getenv("JIRA_SERVER", "")
    JIRA_USERNAME = os.getenv("JIRA_USERNAME", "")
    JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN", "")
    JIRA_PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY", "AUTO")

    class DIRECTORIES:
        """Container for directories used by automation."""

        BASE = None
        TEMP = None
        OUTPUT = None
        TRAFFIC_JSON = None


# Set up directories after class definition to avoid NameError
if CONFIG := Configuration():
    Configuration.DIRECTORIES.BASE = (
        Path(os.getenv("ROBOT_ARTIFACTS", "/tmp/robocorp-temp")) if Configuration.IS_ROBOCORP else Path().cwd()
    )
    Configuration.DIRECTORIES.TEMP = Configuration.DIRECTORIES.BASE / "temp"
    Configuration.DIRECTORIES.OUTPUT = Configuration.DIRECTORIES.BASE / "output"
    Configuration.DIRECTORIES.TRAFFIC_JSON = Configuration.DIRECTORIES.OUTPUT / "traffic.json"
