"""Tests for workflow process."""

import pytest

from workflow.process import TrafficDataProcessor


class TestTrafficDataProcessor:
    """Test cases for TrafficDataProcessor."""

    @pytest.fixture
    def processor(self):
        """Create a TrafficDataProcessor instance."""
        with patch("workflow.process.HTTP"), patch("workflow.process.JSON"), patch("workflow.process.Tables"):
            return TrafficDataProcessor()

    def test_download_traffic_data_success(self, processor):
        """Test successful traffic data download."""
        processor.http.download = Mock()
        processor.download_traffic_data()
        processor.http.download.assert_called_once()

    def test_download_traffic_data_failure(self, processor):
        """Test traffic data download failure."""
        processor.http.download = Mock(side_effect=Exception("Download failed"))
        with pytest.raises(DataDownloadError):
            processor.download_traffic_data()

    def test_load_traffic_data_as_table(self, processor, sample_traffic_data):
        """Test loading traffic data as table."""
        processor.json.load_json_from_file = Mock(return_value=sample_traffic_data)
        processor.table.create_table = Mock(return_value=[])
        result = processor.load_traffic_data_as_table()
        assert result == []

    def test_filter_and_sort_traffic_data(self, processor):
        """Test filtering and sorting traffic data."""
        mock_data = Mock()
        processor.table.filter_table_by_column = Mock()
        processor.table.sort_table_by_column = Mock()
        assert processor.table.filter_table_by_column.call_count == 2
        processor.table.sort_table_by_column.assert_called_once()

    def test_get_latest_data_by_country(self, processor):
        """Test getting latest data by country."""
        mock_grouped_data = [[{"country": "USA"}], [{"country": "CAN"}]]
        processor.table.group_table_by_column = Mock(return_value=mock_grouped_data)
        processor.table.pop_table_row = Mock(side_effect=lambda x: x[0])
        result = processor.get_latest_data_by_country(mock_grouped_data)
        assert len(result) == 2

    def test_create_work_item_payloads(self, processor):
        """Test creating work item payloads."""
        traffic_data = [{"SpatialDim": "USA", "TimeDim": "2020", "NumericValue": 4.5}]
        payloads = processor.create_work_item_payloads(traffic_data)
        assert len(payloads) == 1
        assert payloads[0]["country"] == "USA"
        assert payloads[0]["year"] == "2020"
        assert payloads[0]["rate"] == 4.5

    def test_save_work_item_payloads(self, processor):
        """Test saving work item payloads."""
        payloads = [{"country": "USA", "year": "2020", "rate": 4.5}]
        with patch("workflow.process.workitems") as mock_workitems:
            processor.save_work_item_payloads(payloads)
            assert mock_workitems.outputs.create.call_count == 1

    def test_save_work_item_payloads_failure(self, processor):
        """Test work item creation failure."""
        payloads = [{"country": "USA", "year": "2020", "rate": 4.5}]
        with patch("workflow.process.workitems") as mock_workitems:
            mock_workitems.outputs.create.side_effect = Exception("Creation failed")
            with pytest.raises(WorkItemCreationError):
                processor.save_work_item_payloads(payloads)

    def test_process_complete_workflow(self, processor):
        """Test complete processing workflow."""
        with (
            patch.object(processor, "download_traffic_data") as mock_download,
            patch.object(processor, "load_traffic_data_as_table", return_value=[]) as mock_load,
            patch.object(processor, "filter_and_sort_traffic_data", return_value=[]) as mock_filter,
            patch.object(processor, "get_latest_data_by_country", return_value=[]) as mock_latest,
            patch.object(processor, "create_work_item_payloads", return_value=[]) as mock_create,
            patch.object(processor, "save_work_item_payloads") as mock_save,
        ):
            processor.process()
            mock_download.assert_called_once()
            mock_load.assert_called_once()
            mock_filter.assert_called_once()
            mock_latest.assert_called_once()
            mock_create.assert_called_once()
            mock_save.assert_called_once()
