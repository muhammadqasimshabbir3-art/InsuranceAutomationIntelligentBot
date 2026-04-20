"""Configuration constants."""


class ConfigConstants:
    """Configuration constants."""

    # Default values
    DEFAULT_JIRA_PROJECT_KEY = "AUTO"
    DEFAULT_REPORT_FOLDER = "Reports"

    # Credential groups
    CREDENTIAL_GROUPS = ["SharePoint", "Jira"]

    # Jira issue labels
    JIRA_LABELS_AUTOMATION = ["automation", "insurance", "bot"]
    JIRA_LABELS_ERROR = ["automation", "insurance", "bot", "error"]

    # Issue types
    JIRA_ISSUE_TYPE_TASK = "Task"
    JIRA_ISSUE_TYPE_SUBTASK = "Sub-task"

    # Status values
    JIRA_STATUS_DONE = "Done"
    JIRA_STATUS_IN_PROGRESS = "In Progress"
