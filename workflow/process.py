"""
Traffic data processing workflow for Inhuman Insurance Robot.
"""

from RPA.HTTP import HTTP
from RPA.JSON import JSON
from RPA.Robocorp.WorkItems import WorkItems
from RPA.Tables import Tables

from libraries.config import CONFIG
from libraries.exception import DataDownloadError, TrafficDataProcessingError, WorkItemCreationError
from libraries.logging_file import logger


class TrafficDataProcessor:
    """Process traffic data and create work items."""

    def __init__(self):
        """Initialize the processor."""
        self.http = HTTP()
        self.json = JSON()
        self.table = Tables()
        self.workitems = WorkItems()
        self.traffic_json_file_path = str(CONFIG.DIRECTORIES.TRAFFIC_JSON)

        # JSON data keys
        self.country_key = "SpatialDim"
        self.year_key = "TimeDim"
        self.rate_key = "NumericValue"
        self.gender_key = "Dim1"

    def download_traffic_data(self) -> None:
        """
        Download traffic data from the source.

        Raises:
            DataDownloadError: If download fails
        """
        try:
            logger.info("Downloading traffic data...")
            self.http.download(
                url="https://github.com/robocorp/inhuman-insurance-inc/raw/main/RS_198.json",
                target_file=self.traffic_json_file_path,
                overwrite=True,
            )
            logger.info(f"Traffic data downloaded to {self.traffic_json_file_path}")
        except Exception as e:
            logger.error(f"Failed to download traffic data: {str(e)}")
            raise DataDownloadError(f"Failed to download traffic data: {str(e)}") from e

    def load_traffic_data_as_table(self):
        """
        Load traffic data from JSON file as a table.

        Returns:
            Table: Traffic data as a table

        Raises:
            TrafficDataProcessingError: If loading fails
        """
        try:
            json_data = self.json.load_json_from_file(self.traffic_json_file_path)
            return self.table.create_table(json_data["value"])
        except Exception as e:
            logger.error(f"Failed to load traffic data: {str(e)}")
            raise TrafficDataProcessingError(f"Failed to load traffic data: {str(e)}") from e

    def filter_and_sort_traffic_data(self, data):
        """
        Filter and sort traffic data.

        Args:
            data: Table data to filter and sort

        Returns:
            Table: Filtered and sorted data
        """
        max_rate = 5.0
        both_genders = "BTSX"
        self.table.filter_table_by_column(data, self.rate_key, "<", max_rate)
        self.table.filter_table_by_column(data, self.gender_key, "==", both_genders)
        self.table.sort_table_by_column(data, self.year_key, False)
        return data

    def get_latest_data_by_country(self, data):
        """
        Get the latest data entry for each country.

        Args:
            data: Table data grouped by country

        Returns:
            List: Latest data entries by country
        """
        data = self.table.group_table_by_column(data, self.country_key)
        latest_data_by_country = []
        for group in data:
            first_row = self.table.pop_table_row(group)
            latest_data_by_country.append(first_row)
        return latest_data_by_country

    def create_work_item_payloads(self, traffic_data):
        """
        Create work item payloads from traffic data.

        Args:
            traffic_data: List of traffic data rows

        Returns:
            List: List of payload dictionaries
        """
        payloads = []
        for row in traffic_data:
            payload = dict(
                country=row[self.country_key],
                year=row[self.year_key],
                rate=row[self.rate_key],
            )
            payloads.append(payload)
        return payloads

    def save_work_item_payloads(self, payloads) -> None:
        """
        Save work items to the output queue.

        Args:
            payloads: List of payload dictionaries

        Raises:
            WorkItemCreationError: If work item creation fails
        """
        try:
            for payload in payloads:
                variables = dict(traffic_data=payload)
                self.workitems.outputs.create(variables)
            logger.info(f"Created {len(payloads)} work items")
        except Exception as e:
            logger.error(f"Failed to create work items: {str(e)}")
            raise WorkItemCreationError(f"Failed to create work items: {str(e)}") from e

    def process(self) -> None:
        """
        Execute the complete traffic data processing workflow.

        Raises:
            Exception: If any step in the workflow fails
        """
        logger.info("Starting traffic data processing workflow")
        self.download_traffic_data()
        traffic_data = self.load_traffic_data_as_table()
        filtered_data = self.filter_and_sort_traffic_data(traffic_data)
        filtered_data = self.get_latest_data_by_country(filtered_data)
        payloads = self.create_work_item_payloads(filtered_data)
        self.save_work_item_payloads(payloads)
        logger.info("Traffic data processing workflow completed successfully")
