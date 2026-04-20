"""
Inhuman Insurance Robot - Main Entry Point.

This module represents a Digital Worker for processing traffic data.
It is designed to work in both local and Robocorp environments.

Important:
    Be sure to run 'pre-commit' before pushing changes to ensure code quality.
"""

from datetime import datetime
from pathlib import Path

from robocorp.tasks import task

from libraries.exception import DataDownloadError, TrafficDataProcessingError, WorkItemCreationError
from libraries.logging_file import log_build_info, logger
from libraries.setup_manager import SetupManager
from workflow.workflow import run_workflow

# Ensure output directory exists before robocorp.tasks starts logging
# This must be done at module level, before the task decorator runs
# In Robocorp, this uses the artifactsDir from robot.yaml (which is "output")
Path("output").mkdir(parents=True, exist_ok=True)


@task
def task() -> None:
    """
    Main entry point for the Digital Worker.

    This function:
    1. Sets up Jira integration
    2. Sets up Bitbucket integration
    3. Creates Jira issue for tracking
    4. Executes the workflow
    5. Updates Jira issue with results

    Returns:
        None

    Raises:
        Exception: Any exceptions raised during execution are logged and re-raised.
    """

    # Initialize setup manager
    setup = SetupManager()

    # Setup Jira
    jira_setup = setup.setup_jira()
    if jira_setup:
        setup.create_jira_issue()

    # Setup Bitbucket
    bitbucket_setup = setup.setup_bitbucket()
    if bitbucket_setup:
        logger.info("Bitbucket integration ready")

    # Execute workflow
    try:
        run_workflow()

        # Update Jira issue on success
        if jira_setup:
            from constants.config_constants import ConfigConstants

            success_comment = f"""
Automation completed successfully!
- End Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- Status: Success
            """.strip()
            setup.update_jira_issue_status(ConfigConstants.JIRA_STATUS_DONE, success_comment)

        logger.info("=" * 60)
        logger.info("Automation completed successfully")
        logger.info("=" * 60)

    except (DataDownloadError, TrafficDataProcessingError, WorkItemCreationError) as e:
        setup.handle_error(e)
        logger.error(f"Workflow failed: {type(e).__name__}")
        raise

    except Exception as e:
        setup.handle_error(e)
        logger.exception("Unexpected error occurred")
        raise


if __name__ == "__main__":
    """Entry point when running the script directly."""
    try:
        log_build_info()
    except Exception as e:
        logger.error(f"Failed to log build info: {e}")

    logger.info("Starting Inhuman Insurance Robot")
    task()
    logger.info("Inhuman Insurance Robot task complete")
