"""Service for work item operations."""

from typing import List

from RPA.Robocorp.WorkItems import WorkItems

from libraries.exception import WorkItemCreationError
from libraries.logging_file import logger
from models.traffic_data import TrafficData, WorkItemPayload


class WorkItemService:
    """Service for handling work item operations."""

    def __init__(self):
        """Initialize work item service."""
        self.workitems = WorkItems()

    def create_payloads_from_traffic_data(self, traffic_data: List[TrafficData]) -> List[WorkItemPayload]:
        """
        Create work item payloads from traffic data models.

        Args:
            traffic_data: List of TrafficData models

        Returns:
            List of WorkItemPayload models
        """
        payloads = [WorkItemPayload.from_traffic_data(data) for data in traffic_data]
        logger.info(f"Created {len(payloads)} work item payloads from traffic data")
        return payloads

    def save_work_items(self, payloads: List[WorkItemPayload]) -> None:
        """
        Save work items to the output queue.

        Args:
            payloads: List of WorkItemPayload models

        Raises:
            WorkItemCreationError: If work item creation fails
        """
        try:
            for payload in payloads:
                variables = dict(traffic_data=payload.to_dict())
                self.workitems.outputs.create(variables)
            logger.info(f"Successfully created {len(payloads)} work items")
        except Exception as e:
            logger.error(f"Failed to create work items: {str(e)}")
            raise WorkItemCreationError(f"Failed to create work items: {str(e)}") from e
