"""Traffic data processing workflow."""

from libraries.logging_file import logger
from services.data_service import DataService
from services.file_service import FileService
from services.sharepoint_service import SharePointService
from services.workitem_service import WorkItemService


class TrafficWorkflow:
    """Orchestrates the traffic data processing workflow."""

    def __init__(self):
        """Initialize workflow with services."""
        self.data_service = DataService()
        self.workitem_service = WorkItemService()
        self.file_service = FileService()
        self.sharepoint_service = SharePointService()

    def execute(self) -> None:
        """
        Execute the complete traffic data processing workflow.

        This method orchestrates:
        1. Download traffic data
        2. Load and filter data
        3. Get latest data by country
        4. Convert to models
        5. Create work item payloads
        6. Save work items
        7. Save output data to files
        8. Upload data to SharePoint

        Raises:
            Exception: If any step in the workflow fails
        """
        logger.info("Starting traffic data processing workflow")

        # Download data
        self.data_service.download_traffic_data()

        # Load data
        raw_data = self.data_service.load_traffic_data()

        # Filter data
        filtered_data = self.data_service.filter_traffic_data(raw_data)

        # Get latest by country
        latest_data = self.data_service.get_latest_by_country(filtered_data)

        # Convert to models
        traffic_models = self.data_service.convert_to_models(latest_data)

        # Create work item payloads
        payloads = self.workitem_service.create_payloads_from_traffic_data(traffic_models)

        # Save work items
        self.workitem_service.save_work_items(payloads)

        # Save output data to files
        logger.info("Saving output data to files...")

        # Save individual files
        traffic_data_file = self.file_service.save_traffic_data_json(traffic_models)
        work_items_file = self.file_service.save_work_items_json(payloads)

        # Save combined output file
        output_file = self.file_service.save_combined_output(traffic_models, payloads)
        logger.info(f"Output data saved to: {output_file}")

        # Upload to SharePoint if available
        files_to_upload = [output_file, traffic_data_file, work_items_file]

        if self.sharepoint_service.is_available():
            logger.info("Uploading output data to SharePoint...")
            upload_results = self.sharepoint_service.upload_multiple_files(files_to_upload)

            successful_uploads = sum(1 for success in upload_results.values() if success)
            total_files = len(upload_results)

            if successful_uploads == total_files:
                logger.info(f"Successfully uploaded all {total_files} files to SharePoint")
            elif successful_uploads > 0:
                logger.warning(f"Uploaded {successful_uploads} out of {total_files} files to SharePoint")
            else:
                logger.warning("Failed to upload files to SharePoint, but workflow continues")
        else:
            logger.info("SharePoint not available, skipping upload")

        logger.info("Traffic data processing workflow completed successfully")
