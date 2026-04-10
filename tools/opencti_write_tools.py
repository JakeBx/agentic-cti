import os
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from pycti import OpenCTIApiClient

from .opencti_tools import _get_client

# Standard OpenCTI TLP marking definition IDs (STIX 2.1 spec)
_TLP_IDS = {
    "TLP:CLEAR": "marking-definition--613f2e26-407d-48c7-9eca-b8e91ba519f9",
    "TLP:GREEN": "marking-definition--34098fce-860f-48ae-8e50-ebd3cc5e41da",
    "TLP:AMBER": "marking-definition--f88d31f6-486f-44da-b317-01333bde0b82",
    "TLP:RED": "marking-definition--5e57c739-391a-4eb3-b6be-7d15ca92d5ed",
}

_DEFAULT_TLP = "TLP:AMBER"


def _tlp_id(tlp_level: str = _DEFAULT_TLP) -> str:
    """Returns the OpenCTI marking definition ID for a TLP level."""
    tid = _TLP_IDS.get(tlp_level.upper())
    if tid is None:
        raise ValueError(f"Unknown TLP level: {tlp_level}. Valid values: {list(_TLP_IDS)}")
    return tid


def create_report(
    name: str,
    content: str,
    tlp_level: str = _DEFAULT_TLP,
    report_types: Optional[list] = None,
) -> Dict[str, Any]:
    """
    Creates a Report object in OpenCTI from agent-synthesised intelligence.

    Args:
        name (str): Title of the report.
        content (str): The body / description of the report (markdown supported).
        tlp_level (str): TLP marking for the report. Defaults to TLP:AMBER.
            Valid values: 'TLP:CLEAR', 'TLP:GREEN', 'TLP:AMBER', 'TLP:RED'.
        report_types (list, optional): OpenCTI report type tags.
            Defaults to ["threat-report"].

    Returns:
        Dict[str, Any]: The created report object with its OpenCTI ID.
    """
    if report_types is None:
        report_types = ["threat-report"]

    published = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    result = _get_client().report.create(
        name=name,
        description=content,
        report_types=report_types,
        published=published,
        objectMarkingIds=[_tlp_id(tlp_level)],
    )
    return {"id": result.get("id"), "name": name, "tlp": tlp_level, "published": published}


def create_note(
    content: str,
    abstract: str = "",
    tlp_level: str = _DEFAULT_TLP,
    object_ids: Optional[list] = None,
) -> Dict[str, Any]:
    """
    Creates a Note object in OpenCTI to capture analyst observations or
    agent-generated commentary attached to existing CTI objects.

    Args:
        content (str): The full body of the note (markdown supported).
        abstract (str): A short summary / headline for the note.
        tlp_level (str): TLP marking. Defaults to TLP:AMBER.
        object_ids (list, optional): List of OpenCTI object IDs this note relates to.

    Returns:
        Dict[str, Any]: The created note object with its OpenCTI ID.
    """
    result = _get_client().note.create(
        attribute_abstract=abstract or content[:120],
        content=content,
        objectMarkingIds=[_tlp_id(tlp_level)],
        objects=object_ids or [],
    )
    return {"id": result.get("id"), "abstract": abstract, "tlp": tlp_level}


def create_indicator(
    name: str,
    pattern: str,
    pattern_type: str = "stix",
    tlp_level: str = _DEFAULT_TLP,
    description: str = "",
) -> Dict[str, Any]:
    """
    Creates an Indicator (IOC) object in OpenCTI.

    Args:
        name (str): Human-readable name for the indicator (e.g. 'Malicious IP 1.2.3.4').
        pattern (str): The detection pattern string.
            For STIX patterns, use format: "[ipv4-addr:value = '1.2.3.4']"
            For Sigma: provide the full YAML rule.
            For YARA: provide the full YARA rule text.
        pattern_type (str): Pattern language. One of: 'stix', 'sigma', 'yara', 'tanium-signal'.
            Defaults to 'stix'.
        tlp_level (str): TLP marking. Defaults to TLP:AMBER.
        description (str): Optional context describing the indicator.

    Returns:
        Dict[str, Any]: The created indicator with its OpenCTI ID.
    """
    valid_types = {"stix", "sigma", "yara", "tanium-signal", "spl", "eql", "kql"}
    if pattern_type not in valid_types:
        raise ValueError(f"Invalid pattern_type '{pattern_type}'. Valid: {valid_types}")

    result = _get_client().indicator.create(
        name=name,
        description=description,
        pattern=pattern,
        pattern_type=pattern_type,
        objectMarkingIds=[_tlp_id(tlp_level)],
    )
    return {"id": result.get("id"), "name": name, "pattern_type": pattern_type, "tlp": tlp_level}


def create_relationship(
    from_id: str,
    to_id: str,
    relationship_type: str,
    description: str = "",
    tlp_level: str = _DEFAULT_TLP,
) -> Dict[str, Any]:
    """
    Creates a STIX relationship between two existing OpenCTI objects.

    Common relationship types:
        - 'uses'       : Threat actor/campaign → malware/tool/technique
        - 'targets'    : Threat actor/campaign → identity/sector/system
        - 'attributed-to' : Campaign/intrusion-set → threat actor
        - 'indicates'  : Indicator → malware/tool/campaign
        - 'mitigates'  : Course-of-action → attack-pattern

    Args:
        from_id (str): OpenCTI ID of the source object.
        to_id (str): OpenCTI ID of the target object.
        relationship_type (str): STIX relationship type (e.g. 'uses', 'targets').
        description (str): Optional description for the relationship.
        tlp_level (str): TLP marking. Defaults to TLP:AMBER.

    Returns:
        Dict[str, Any]: The created relationship with its OpenCTI ID.
    """
    result = _get_client().stix_core_relationship.create(
        fromId=from_id,
        toId=to_id,
        relationship_type=relationship_type,
        description=description,
        objectMarkingIds=[_tlp_id(tlp_level)],
    )
    return {
        "id": result.get("id"),
        "from_id": from_id,
        "to_id": to_id,
        "relationship_type": relationship_type,
        "tlp": tlp_level,
    }


opencti_write_tools = [create_report, create_note, create_indicator, create_relationship]
