"""Main workflow for processing traffic data."""

from libraries.exception import DataDownloadError, TrafficDataProcessingError, WorkItemCreationError
from libraries.logging_file import logger
from workflows.traffic_workflow import TrafficWorkflow


def run_workflow() -> None:
    """
    Execute the main workflow process.

    This function orchestrates the complete traffic data processing workflow.

    Raises:
        Exception: If any step in the workflow fails
    """
    workflow = TrafficWorkflow()
    try:
        workflow.execute()
        logger.info("=" * 60)
        logger.info("Workflow completed successfully")
        logger.info("=" * 60)
    except DataDownloadError as e:
        logger.error(f"Failed to download traffic data{e}")
        raise
    except TrafficDataProcessingError as e:
        logger.error(f"Failed to process traffic data{e}")
        raise
    except WorkItemCreationError as e:
        logger.error(f"Failed to create work items{e}")
        raise
    except Exception as e:
        logger.exception(f"Unexpected error in workflow{e}")
        raise
