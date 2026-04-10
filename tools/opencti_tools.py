import os
from typing import List, Dict, Any
from pycti import OpenCTIApiClient

_client = None


def _get_client() -> OpenCTIApiClient:
    """Lazy factory: returns a module-level singleton OpenCTIApiClient.

    The client is created on first call, not at import time, so importing this
    module never triggers a network connection or reads env-vars prematurely.
    """
    global _client
    if _client is None:
        _client = OpenCTIApiClient(
            url=os.environ.get("OPENCTI_URL"),
            token=os.environ.get("OPENCTI_TOKEN"),
            custom_headers="Request-Timeout:600",
        )
    return _client


def _build_filter(entity_types: List[str]) -> Dict:
    """Builds and returns a filter dict for a list of entity types."""
    return {
            "mode": "and",
            "filters": [
                {
                    "key": "entity_type",
                    "values": ["Stix-Core-Object"],
                    "operator": "eq",
                    "mode": "or"
                }
            ],
            "filterGroups": [
                {
                    "mode": "and",
                    "filters": [
                        {
                            "key": "entity_type",
                            "operator": "eq",
                            "values": entity_types,
                            "mode": "or"
                        }
                    ],
                    "filterGroups": []
                }
            ]
        }


def _postprocess(results: List[Dict[str, Any]], keys: List[str]) -> List[Dict[str, Any]]:
    """Extracts specified keys from a list of entity dictionaries."""
    return [
        {key: entity.get(key, '') for key in keys}
        for entity in results
    ]


def search_analyses(search_term: str, max_results: int = 50, n_days: int = 30) -> List[Dict[str, Any]]:
    """
    Performs a search for OpenCTI notes and reports types of analyses data.
    The entity type is added to each result.

    Args:
        search_term (str): The term to search for.
        max_results (int, optional): The maximum number of results to return for each type. Defaults to 50.
        n_days (int, optional): The number of previous days to search for reports. Defaults to 30.

    Returns:
        List[dict]: A list of dictionaries with entity details, including entity_type.
    """
    analyses_filters = _build_filter(entity_types=["Note", "Report"])
    analyses_results = _get_client().stix_core_object.list(search=search_term, first=max_results, filters=analyses_filters)

    analyses_keys = ['name', 'description', 'entity_type', 'externalReferences', 'last_seen', 'url']

    return _postprocess(analyses_results, analyses_keys)


def search_threats(search_term: str, max_results: int = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of intrusion sets and campaigns from the threats data in OpenCTI.

    Args:
        search_term (str): The term to search for.
        max_results (int, optional): The maximum number of results to return. Defaults to 50.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries with entity details.
    """
    limit = min(1_000, max_results)
    entity_types = ["Intrusion-Set", "Campaign"]
    filters = _build_filter(entity_types=entity_types)
    results = _get_client().stix_core_object.list(search=search_term, first=limit, filters=filters)
    
    keys = ['name', 'description', 'entity_type', 'externalReferences']
    return _postprocess(results, keys)


def search_techniques(search_term: str, max_results: int = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of attack patterns and courses of action from from the techniques data in OpenCTI.

    Args:
        search_term (str): The term to search for.
        max_results (int, optional): The maximum number of results to return. Defaults to 50.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries with entity details.
    """
    limit = min(1_000, max_results)
    entity_types = ["Attack-Pattern", "Course-Of-Action"]
    filters = _build_filter(entity_types=entity_types)
    results = _get_client().stix_core_object.list(search=search_term, first=limit, filters=filters)
    
    keys = ['name', 'description', 'entity_type', 'externalReferences']
    return _postprocess(results, keys)


def search_arsenal(search_term: str, max_results: int = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of Malware, tools, and vulnerabilities from the OpenCTI Arsenal threat intelligence data.

    Args:
        search_term (str): The term to search for.
        max_results (int, optional): The maximum number of results to return. Defaults to 50.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries with entity details.
    """
    limit = min(1_000, max_results)
    entity_types = ["Malware", "Tool", "Vulnerability"]
    filters = _build_filter(entity_types=entity_types)
    results = _get_client().stix_core_object.list(search=search_term, first=limit, filters=filters)
    
    keys = ['name', 'description', 'entity_type', 'externalReferences']
    return _postprocess(results, keys)


def get_systems() -> List[Dict[str, Any]]:
    """
    Retrieves a list of systems from OpenCTI. Will return all systems stored in OpenCTI

    Args:
        
    Returns:
        List[Dict[str, Any]]: A list of dictionaries with system details.
    """
    filters = _build_filter(entity_types=["System"])
    results = _get_client().stix_core_object.list(search="", first=50, filters=filters)
    
    keys = ['name', 'description', 'entity_type', 'externalReferences']
    return _postprocess(results, keys)


opencti_tools = [
    search_analyses,
    search_threats,
    search_techniques,
    search_arsenal,
    get_systems,
]
