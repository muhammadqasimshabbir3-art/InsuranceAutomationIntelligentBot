"""Unit tests for exception module."""

from libraries.exception import DataDownloadError, TrafficDataProcessingError, WorkItemCreationError


class TestExceptions:
    """Test cases for custom exceptions."""

    def test_traffic_data_processing_error(self):
        """Test TrafficDataProcessingError exception."""
        error = TrafficDataProcessingError("Test error")
        assert str(error) == "Test error"
        assert isinstance(error, Exception)

    def test_work_item_creation_error(self):
        """Test WorkItemCreationError exception."""
        error = WorkItemCreationError("Test error")
        assert str(error) == "Test error"
        assert isinstance(error, Exception)

    def test_data_download_error(self):
        """Test DataDownloadError exception."""
        error = DataDownloadError("Test error")
        assert str(error) == "Test error"
        assert isinstance(error, Exception)

    def test_exception_inheritance(self):
        """Test that custom exceptions inherit from Exception."""
        assert issubclass(TrafficDataProcessingError, Exception)
        assert issubclass(WorkItemCreationError, Exception)
        assert issubclass(DataDownloadError, Exception)

    def test_exception_with_cause(self):
        """Test exception with cause."""
        original_error = ValueError("Original error")
        try:
            raise original_error
        except ValueError:
            error = DataDownloadError("Download failed")
            assert str(error) == "Download failed"
            assert isinstance(error, DataDownloadError)
