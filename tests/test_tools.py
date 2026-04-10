import pytest
from unittest.mock import MagicMock, patch

from tools.opencti_tools import (
    _build_filter,
    get_systems,
    search_analyses,
    search_techniques,
    search_threats,
    search_arsenal,
)


# ---------------------------------------------------------------------------
# _build_filter
# ---------------------------------------------------------------------------

def test_build_filter_returns_well_formed_dict():
    """_build_filter should return a dict with the correct shape and the given entity types."""
    result = _build_filter(["Malware", "Tool"])

    assert isinstance(result, dict)
    assert result["mode"] == "and"
    assert "filters" in result
    assert "filterGroups" in result

    # Entity types must appear in the nested filterGroup
    inner_filters = result["filterGroups"][0]["filters"]
    assert inner_filters[0]["values"] == ["Malware", "Tool"]


# ---------------------------------------------------------------------------
# Search tools — parametrized fixture
# ---------------------------------------------------------------------------

@pytest.fixture
def mock_client():
    """Pytest fixture: patches _get_client so no real OpenCTI connection is made."""
    client = MagicMock()
    client.stix_core_object.list.return_value = [
        {'id': 'stix-core-object-1', 'name': 'mock_object', 'entity_type': 'Malware'}
    ]
    with patch('tools.opencti_tools._get_client', return_value=client):
        yield client


search_functions = [search_analyses, search_threats, search_techniques, search_arsenal]


@pytest.mark.parametrize("search_fn", search_functions, ids=[f.__name__ for f in search_functions])
def test_search_tool_returns_list_of_dicts(search_fn, mock_client):
    """Each search function must return a non-empty list of dicts when the client returns one item."""
    result = search_fn(search_term="test", max_results=1)

    assert isinstance(result, list), f"{search_fn.__name__} did not return a list"
    assert len(result) == 1, f"{search_fn.__name__} did not return exactly one item"
    assert isinstance(result[0], dict), f"{search_fn.__name__} did not return a list of dicts"


def test_get_systems_returns_list_of_dicts(mock_client):
    """get_systems must return a list of dicts with at least a 'name' key."""
    mock_client.stix_core_object.list.return_value = [{'name': 'SOHO router', 'entity_type': 'System'}]

    result = get_systems()

    assert isinstance(result, list)
    assert len(result) == 1
    assert isinstance(result[0], dict)
    assert result[0].get('name') == 'SOHO router'
