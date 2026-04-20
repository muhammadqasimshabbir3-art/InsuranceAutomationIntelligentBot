"""Service for file operations."""

import json
from datetime import datetime
from pathlib import Path
from typing import List
from libraries.config import CONFIG
from libraries.logging_file import logger
from models.traffic_data import TrafficData, WorkItemPayload


class FileService:
    """Service for handling file operations."""

    def __init__(self):
        """Initialize file service."""
        self.output_dir = Path(CONFIG.DIRECTORIES.OUTPUT)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def save_traffic_data_json(self, traffic_data: List[TrafficData], filename: str = None) -> Path:
        """
        Save traffic data to JSON file.

        Args:
            traffic_data: List of TrafficData models
            filename: Optional custom filename (defaults to timestamped name)

        Returns:
            Path to saved file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"traffic_data_{timestamp}.json"

        file_path = self.output_dir / filename

        # Convert models to dictionaries
        data_dict = [
            {"country": item.country, "year": item.year, "rate": item.rate, "gender": item.gender}
            for item in traffic_data
        ]

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data_dict, f, indent=2, ensure_ascii=False)

        logger.info(f"Saved traffic data to {file_path}")
        return file_path

    def save_work_items_json(self, payloads: List[WorkItemPayload], filename: str = None) -> Path:
        """
        Save work item payloads to JSON file.

        Args:
            payloads: List of WorkItemPayload models
            filename: Optional custom filename (defaults to timestamped name)

        Returns:
            Path to saved file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"work_items_{timestamp}.json"

        file_path = self.output_dir / filename

        # Convert models to dictionaries
        data_dict = [payload.to_dict() for payload in payloads]

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data_dict, f, indent=2, ensure_ascii=False)

        logger.info(f"Saved work items to {file_path}")
        return file_path

    def save_combined_output(
        self, traffic_data: List[TrafficData], payloads: List[WorkItemPayload], filename: str = None
    ) -> Path:
        """
        Save combined output (traffic data and work items) to JSON file.

        Args:
            traffic_data: List of TrafficData models
            payloads: List of WorkItemPayload models
            filename: Optional custom filename (defaults to timestamped name)

        Returns:
            Path to saved file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"output_{timestamp}.json"

        file_path = self.output_dir / filename

        output_data = {
            "timestamp": datetime.now().isoformat(),
            "traffic_data": [
                {"country": item.country, "year": item.year, "rate": item.rate, "gender": item.gender}
                for item in traffic_data
            ],
            "work_items": [payload.to_dict() for payload in payloads],
            "summary": {"total_countries": len(traffic_data), "total_work_items": len(payloads)},
        }

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)

        logger.info(f"Saved combined output to {file_path}")
        return file_path
