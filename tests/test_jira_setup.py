"""Unit tests for jira_setup module."""

import pytest

from libraries.jira_setup import JiraManager


class TestJiraManager:
    """Test cases for JiraManager class."""

    @pytest.fixture
    def mock_jira_client(self):
        """Mock JIRA client."""
        mock = MagicMock()
        mock_issue = MagicMock()
        mock_issue.key = "TEST-123"
        mock_issue.fields.summary = "Test Issue"
        mock_issue.fields.description = "Test Description"
        mock_issue.fields.status.name = "Open"
        mock_issue.fields.assignee = None
        mock_issue.fields.reporter = None
        mock_issue.fields.created = "2024-01-01T00:00:00"
        mock_issue.fields.updated = "2024-01-01T00:00:00"
        mock_issue.fields.priority = None
        mock_issue.fields.labels = []
        mock_issue.fields.project.key = "TEST"
        mock.create_issue.return_value = mock_issue
        mock.issue.return_value = mock_issue
        mock.search_issues.return_value = [mock_issue]
        mock.add_comment.return_value = None
        mock.transition_issue.return_value = None
        return mock

    @pytest.fixture
    def jira_manager(self, mock_jira_client):
        """Create JiraManager instance with mocked JIRA client."""
        with patch("libraries.jira_setup.JIRA") as mock_jira_class:
            mock_jira_class.return_value = mock_jira_client
            manager = JiraManager(
                server="https://test.atlassian.net", username="test@example.com", api_token="test_token"
            )
            manager.jira = mock_jira_client
            return manager

    def test_initialization(self, jira_manager):
        """Test JiraManager initialization."""
        assert jira_manager.server == "https://test.atlassian.net"
        assert jira_manager.username == "test@example.com"
        assert jira_manager.api_token == "test_token"
        assert jira_manager.jira is not None

    def test_connect_success(self, mock_jira_client):
        """Test successful connection to Jira."""
        with patch("libraries.jira_setup.JIRA") as mock_jira_class:
            mock_jira_class.return_value = mock_jira_client
            manager = JiraManager(
                server="https://test.atlassian.net", username="test@example.com", api_token="test_token"
            )
            assert manager.jira is not None

    def test_connect_failure(self):
        """Test connection failure."""
        with patch("libraries.jira_setup.JIRA", side_effect=Exception("Connection failed")):
            with patch("libraries.jira_setup.logger"):
                manager = JiraManager(
                    server="https://test.atlassian.net", username="test@example.com", api_token="test_token"
                )
                assert manager.jira is None

    def test_create_issue_success(self, jira_manager, mock_jira_client):
        """Test successful issue creation."""
        issue_key = jira_manager.create_issue(project_key="TEST", summary="Test Issue", description="Test Description")
        assert issue_key == "TEST-123"
        mock_jira_client.create_issue.assert_called_once()

    def test_create_issue_with_optional_fields(self, jira_manager, mock_jira_client):
        """Test issue creation with optional fields."""
        issue_key = jira_manager.create_issue(
            project_key="TEST",
            summary="Test Issue",
            description="Test Description",
            assignee="user@example.com",
            priority="High",
            labels=["bug", "urgent"],
            custom_fields={"customfield_10000": "value"},
        )
        assert issue_key == "TEST-123"
        call_args = mock_jira_client.create_issue.call_args
        assert "assignee" in call_args[1]["fields"]
        assert "priority" in call_args[1]["fields"]
        assert "labels" in call_args[1]["fields"]

    def test_create_issue_failure(self, jira_manager, mock_jira_client):
        """Test issue creation failure."""
        mock_jira_client.create_issue.side_effect = Exception("Creation failed")
        issue_key = jira_manager.create_issue(project_key="TEST", summary="Test Issue", description="Test Description")
        assert issue_key is None

    def test_get_issue_success(self, jira_manager, mock_jira_client):
        """Test successful issue retrieval."""
        issue = jira_manager.get_issue("TEST-123")
        assert issue is not None
        assert issue["key"] == "TEST-123"
        assert issue["summary"] == "Test Issue"
        mock_jira_client.issue.assert_called_once_with("TEST-123")

    def test_get_issue_failure(self, jira_manager, mock_jira_client):
        """Test issue retrieval failure."""
        mock_jira_client.issue.side_effect = Exception("Not found")
        issue = jira_manager.get_issue("TEST-123")
        assert issue is None

    def test_update_issue_success(self, jira_manager, mock_jira_client):
        """Test successful issue update."""
        result = jira_manager.update_issue(
            issue_key="TEST-123",
            summary="Updated Summary",
            description="Updated Description",
            assignee="user@example.com",
            status="In Progress",
            labels=["updated"],
        )
        assert result is True
        mock_jira_client.issue.assert_called_once()
        mock_jira_client.transition_issue.assert_called_once()

    def test_update_issue_failure(self, jira_manager, mock_jira_client):
        """Test issue update failure."""
        mock_jira_client.issue.side_effect = Exception("Update failed")
        result = jira_manager.update_issue("TEST-123", summary="Updated")
        assert result is False

    def test_add_comment_success(self, jira_manager, mock_jira_client):
        """Test successful comment addition."""
        result = jira_manager.add_comment("TEST-123", "Test comment")
        assert result is True
        mock_jira_client.issue.assert_called_once_with("TEST-123")
        mock_jira_client.add_comment.assert_called_once()

    def test_add_comment_failure(self, jira_manager, mock_jira_client):
        """Test comment addition failure."""
        mock_jira_client.issue.side_effect = Exception("Comment failed")
        result = jira_manager.add_comment("TEST-123", "Test comment")
        assert result is False

    def test_search_issues_success(self, jira_manager, mock_jira_client):
        """Test successful issue search."""
        results = jira_manager.search_issues("project = TEST", max_results=10)
        assert len(results) == 1
        assert results[0]["key"] == "TEST-123"
        mock_jira_client.search_issues.assert_called_once_with("project = TEST", maxResults=10)

    def test_search_issues_failure(self, jira_manager, mock_jira_client):
        """Test issue search failure."""
        mock_jira_client.search_issues.side_effect = Exception("Search failed")
        results = jira_manager.search_issues("project = TEST")
        assert results == []

    def test_create_subtask_success(self, jira_manager, mock_jira_client):
        """Test successful subtask creation."""
        subtask_key = jira_manager.create_subtask(
            parent_issue_key="TEST-123",
            summary="Subtask",
            description="Subtask description",
            assignee="user@example.com",
        )
        assert subtask_key == "TEST-123"
        mock_jira_client.create_issue.assert_called_once()

    def test_create_subtask_failure(self, jira_manager, mock_jira_client):
        """Test subtask creation failure."""
        mock_jira_client.issue.side_effect = Exception("Subtask failed")
        subtask_key = jira_manager.create_subtask(
            parent_issue_key="TEST-123", summary="Subtask", description="Subtask description"
        )
        assert subtask_key is None
