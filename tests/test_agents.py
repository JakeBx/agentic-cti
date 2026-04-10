import pytest
from unittest.mock import MagicMock, patch

from agents import get_agent_tools, create_agent, _BUILDERS
from evaluations import score_output


# ---------------------------------------------------------------------------
# get_agent_tools
# ---------------------------------------------------------------------------

def test_get_agent_tools_none_returns_empty():
    """'none' as a tool name should return an empty list without error."""
    result = get_agent_tools("none")
    assert result == []


def test_get_agent_tools_unknown_raises():
    """An unrecognised tool name should raise ValueError."""
    with pytest.raises(ValueError, match="Unknown tool name"):
        get_agent_tools(["not_a_real_tool"])


# ---------------------------------------------------------------------------
# create_agent — _BUILDERS registry
# ---------------------------------------------------------------------------

def test_builders_registry_contains_all_types():
    """The _BUILDERS registry must contain all three expected agent types."""
    assert "simple" in _BUILDERS
    assert "all_in_one" in _BUILDERS
    assert "managing" in _BUILDERS


def test_create_agent_unknown_type_raises():
    """An unrecognised agent type in config should raise ValueError."""
    cfg = MagicMock()
    cfg.agent_name = "test_agent"
    cfg.agent_lib.__getitem__.return_value = MagicMock(type="unknown_type")

    with pytest.raises(ValueError, match="Unknown agent type"):
        create_agent(cfg, MagicMock())


# ---------------------------------------------------------------------------
# score_output
# ---------------------------------------------------------------------------

def test_score_output_well_formed_report():
    """A markdown report with headers and recommendations should score positively."""
    report = "# Threat Report\n\nWe recommend patching CVE-2024-1234.\nAPT29 campaign observed."
    scores = score_output(report)

    assert scores["has_markdown_headers"] is True
    assert scores["has_recommendations"] is True
    assert scores["has_threat_actors"] is True
    assert scores["word_count"] > 0


def test_score_output_empty_string():
    """An empty result should return all-false scores with zero word count."""
    scores = score_output("")

    assert scores["word_count"] == 0
    assert scores["has_markdown_headers"] is False
    assert scores["has_recommendations"] is False


def test_score_output_non_string():
    """A non-string result (e.g. agent failure) should not raise and return zero scores."""
    scores = score_output(None)

    assert scores["word_count"] == 0
    assert scores["has_markdown_headers"] is False
