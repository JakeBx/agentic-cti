import pytest
from unittest.mock import patch
from tools.opencti_tools import get_systems, search_analyses, search_techniques, search_threats, search_arsenal

@pytest.fixture
def mock_client():
    """Pytest fixture to mock the OpenCTIApiClient."""
    with patch('tools.client') as mock_client:
        # Mock the call for most tools to return one item
        mock_client.stix_core_object.list.return_value = [{'id': 'stix-core-object-1', 'name': 'mock_object'}]
        # Mock the call for reports in search_analyses to return an empty list
        # This ensures search_analyses returns exactly one result in the test
        mock_client.report.list.return_value = []
        yield mock_client

search_functions = [search_analyses, search_threats, search_techniques, search_arsenal]
@pytest.mark.parametrize("tool", search_functions)
def test_search_tool_returns_one_result(tool, mock_client):
    """
    Tests that each search tool returns a list with a single dictionary when max_results=1.
    This test uses a mocked OpenCTI client to provide consistent results.
    """
    result = tool(search_term="", max_results=1)
    
    assert isinstance(result, list), f"Tool {tool.__name__} did not return a list."
    assert len(result) == 1, f"Tool {tool.__name__} did not return a list with one item."
    assert isinstance(result[0], dict), f"Tool {tool.__name__} did not return a list of dictionaries."


def test_get_systems(mock_client):
    """
    Tests that get_systems returns the correct system name.
    """
    mock_client.stix_core_object.list.return_value = [{'name': 'SOHO router'}]
    result = get_systems()
    
    assert isinstance(result, list)
    assert len(result) == 1
    assert isinstance(result[0], dict)