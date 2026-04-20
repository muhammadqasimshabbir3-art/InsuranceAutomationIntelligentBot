"""Custom exceptions for Inhuman Insurance Robot."""


class TrafficDataProcessingError(Exception):
    """Error occurred during traffic data processing."""

    pass


class WorkItemCreationError(Exception):
    """Error occurred during work item creation."""

    pass


class DataDownloadError(Exception):
    """Error occurred during data download."""

    pass
