"""Service for data operations."""

from typing import List

from RPA.HTTP import HTTP
from RPA.JSON import JSON
from RPA.Tables import Tables

from constants.traffic_constants import TrafficConstants
from libraries.config import CONFIG
from libraries.exception import DataDownloadError, TrafficDataProcessingError
from libraries.logging_file import logger
from models.traffic_data import TrafficData


class DataService:
    """Service for handling data operations."""

    def __init__(self):
        """Initialize data service."""
        self.http = HTTP()
        self.json = JSON()
        self.table = Tables()
        self.traffic_json_file_path = str(CONFIG.DIRECTORIES.TRAFFIC_JSON)

    def download_traffic_data(self) -> None:
        """
        Download traffic data from the source.

        Raises:
            DataDownloadError: If download fails
        """
        try:
            logger.info("Downloading traffic data...")
            self.http.download(
                url=TrafficConstants.TRAFFIC_DATA_URL,
                target_file=self.traffic_json_file_path,
                overwrite=True,
            )
            logger.info(f"Traffic data downloaded to {self.traffic_json_file_path}")
        except Exception as e:
            logger.error(f"Failed to download traffic data: {str(e)}")
            raise DataDownloadError(f"Failed to download traffic data: {str(e)}") from e

    def load_traffic_data(self) -> List[dict]:
        """
        Load traffic data from JSON file.

        Returns:
            List of traffic data dictionaries

        Raises:
            TrafficDataProcessingError: If loading fails
        """
        try:
            json_data = self.json.load_json_from_file(self.traffic_json_file_path)
            return json_data.get("value", [])
        except Exception as e:
            logger.error(f"Failed to load traffic data: {str(e)}")
            raise TrafficDataProcessingError(f"Failed to load traffic data: {str(e)}") from e

    def filter_traffic_data(self, data: List[dict]) -> List[dict]:
        """
        Filter traffic data based on criteria.

        Args:
            data: List of traffic data dictionaries

        Returns:
            Filtered list of traffic data dictionaries
        """
        table_data = self.table.create_table(data)

        # Filter by rate
        self.table.filter_table_by_column(table_data, TrafficConstants.RATE_KEY, "<", TrafficConstants.MAX_RATE)

        # Filter by gender
        self.table.filter_table_by_column(table_data, TrafficConstants.GENDER_KEY, "==", TrafficConstants.BOTH_GENDERS)

        # Sort by year (descending)
        self.table.sort_table_by_column(table_data, TrafficConstants.YEAR_KEY, TrafficConstants.SORT_DESCENDING)

        return list(table_data)

    def get_latest_by_country(self, data: List[dict]) -> List[dict]:
        """
        Get the latest data entry for each country.

        Args:
            data: List of traffic data dictionaries

        Returns:
            List of latest data entries by country
        """
        table_data = self.table.create_table(data)
        grouped_data = self.table.group_table_by_column(table_data, TrafficConstants.COUNTRY_KEY)

        latest_data = []
        for group in grouped_data:
            first_row = self.table.pop_table_row(group)
            latest_data.append(first_row)

        return latest_data

    def convert_to_models(self, data: List[dict]) -> List[TrafficData]:
        """
        Convert dictionary data to TrafficData models.

        Args:
            data: List of traffic data dictionaries

        Returns:
            List of TrafficData models
        """
        return [
            TrafficData.from_dict(
                row,
                country_key=TrafficConstants.COUNTRY_KEY,
                year_key=TrafficConstants.YEAR_KEY,
                rate_key=TrafficConstants.RATE_KEY,
                gender_key=TrafficConstants.GENDER_KEY,
            )
            for row in data
        ]
