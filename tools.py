import os
import requests
from datetime import datetime as dt
from typing import List, Dict, Any
from pycti import OpenCTIApiClient


client = OpenCTIApiClient(
    url=os.environ.get("OPENCTI_URL"), 
    token=os.environ.get("OPENCTI_TOKEN"),
    custom_headers="Request-Timeout:600"    
)


def todays_date() -> str:
    """
    Returns the current date.

    Returns:
        str: Today's date in YYYY-MM-DD format.
    """
    return dt.now().strftime("%Y-%m-%d")


def _filter_factory(entity_type):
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
                            "values": [entity_type],
                            "mode": "or"
                        }
                    ],
                    "filterGroups": []
                }
            ]
        }


def _postprocess_result(results: List[Dict[str, Any]], keys: List[str] = ['externalReferences', 'name', 'description']) -> List[Dict[str, Any]]:
    return [
        {key: system.get(key, '') for key in keys}
        for system in results
        ]



def _get_opencti_entities(entity_type: str, search_term: str, max_results: int = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of entities from OpenCTI based on the specified entity type, search term, and max results.

    Carefully consider search term because it is critical to the performance of returned results.


    Args:
        entity_type (str): The type of entity to search for (e.g., "Note", "Observable", "Campaign", etc.).
        search_term (str, optional): The term to search for within the entities. Defaults to an empty string.
        max_results (int, optional): The maximum number of results to return. Defaults to 50.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries with entity details.
    """
    limit = min(1_000, max_results)
    filters = _filter_factory(entity_type=entity_type)
    results = client.stix_core_object.list(search=search_term, first=limit, filters=filters)
    entities_list = _postprocess_result(results)
    
    return entities_list


def get_opencti_systems() -> List[Dict[str, Any]]:
    """
    Retrieves a list of systems from OpenCTI. Only includes systems entered by the organization.

    Not searchable, will only provide the systems as they are stored in OpenCTI.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries with system details.
    """
    filters = _filter_factory(entity_type="System")
    results = client.stix_core_object.list(search="", first=50, filters=filters)
    systems_list = _postprocess_result(results)
    
    return systems_list


def get_opencti_notes(search_term: str = "", max_results: int = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of notes from OpenCTI.

    Carefully consider search term because it is critical to the performance of returned results.

    Args:
        search_term (str, optional): The term to search for within the notes. Defaults to an empty string.
        max_results (int, optional): The maximum number of results to return. Defaults to 50.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries with note details.
    """
    return _get_opencti_entities(entity_type="Note", search_term=search_term, max_results=max_results)


def get_opencti_observables(search_term: str = "", max_results: int = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of observables from OpenCTI.

    Carefully consider search term because it is critical to the performance of returned results.

    Args:
        search_term (str, optional): The term to search for within the observables. Defaults to an empty string.
        max_results (int, optional): The maximum number of results to return. Defaults to 50.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries with observable details.
    """
    return _get_opencti_entities(entity_type="Observable", search_term=search_term, max_results=max_results)


def get_opencti_campaigns(search_term: str = "", max_results: int = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of campaigns from OpenCTI.

    Carefully consider search term because it is critical to the performance of returned results.

    Args:
        search_term (str, optional): The term to search for within the campaigns. Defaults to an empty string.
        max_results (int, optional): The maximum number of results to return. Defaults to 50.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries with campaign details.
    """
    return _get_opencti_entities(entity_type="Campaign", search_term=search_term, max_results=max_results)


def get_opencti_malwares(search_term: str = "", max_results: int = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of malwares from OpenCTI.

    Carefully consider search term because it is critical to the performance of returned results.


    Args:
        search_term (str, optional): The term to search for within the malwares. Defaults to an empty string.
        max_results (int, optional): The maximum number of results to return. Defaults to 50.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries with malware details.
    """
    return _get_opencti_entities(entity_type="Malware", search_term=search_term, max_results=max_results)


def get_opencti_tools(search_term: str = "", max_results: int = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of tools from OpenCTI.

    Carefully consider search term because it is critical to the performance of returned results.

    Args:
        search_term (str, optional): The term to search for within the tools. Defaults to an empty string.
        max_results (int, optional): The maximum number of results to return. Defaults to 50.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries with tool details.
    """
    return _get_opencti_entities(entity_type="Tool", search_term=search_term, max_results=max_results)


def get_opencti_vulnerabilities(search_term: str = "", max_results: int = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of vulnerabilities from OpenCTI.

    Carefully consider search term because it is critical to the performance of returned results.

    Args:
        search_term (str, optional): The term to search for within the vulnerabilities. Defaults to an empty string.
        max_results (int, optional): The maximum number of results to return. Defaults to 50.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries with vulnerability details.
    """
    return _get_opencti_entities(entity_type="Vulnerability", search_term=search_term, max_results=max_results)


def get_opencti_attack_patterns(search_term: str = "", max_results: int = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of attack patterns from OpenCTI.

    Carefully consider search term because it is critical to the performance of returned results.

    Args:
        search_term (str, optional): The term to search for within the attack patterns. Defaults to an empty string.
        max_results (int, optional): The maximum number of results to return. Defaults to 50.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries with attack pattern details.
    """
    return _get_opencti_entities(entity_type="Attack-Pattern", search_term=search_term, max_results=max_results)


def get_opencti_intrusion_sets(search_term: str = "", max_results: int = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of intrusion sets from OpenCTI.

    Carefully consider search term because it is critical to the performance of returned results.

    Args:
        search_term (str, optional): The term to search for within the intrusion sets. Defaults to an empty string.
        max_results (int, optional): The maximum number of results to return. Defaults to 50.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries with intrusion set details.
    """
    return _get_opencti_entities(entity_type="Intrusion-Set", search_term=search_term, max_results=max_results)


def get_opencti_courses_of_action(search_term: str = "", max_results: int = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of courses of action from OpenCTI.

    Carefully consider search term because it is critical to the performance of returned results.

    Args:
        search_term (str, optional): The term to search for within the courses of action. Defaults to an empty string.
        max_results (int, optional): The maximum number of results to return. Defaults to 50.

    Returns:
        List[Dict[str, Any]]: A list of dictionaries with course of action details.
    """
    return _get_opencti_entities(entity_type="Course-Of-Action", search_term=search_term, max_results=max_results)


def get_opencti_reports(search_term: str, n_days: int = 30, limit: int = 100) -> List[Dict[str, Any]]:
    """
    Performs a search for OpenCTI reports within a timeframe. Ordered by text similarity.

    Carefully consider search term because it is critical to the performance of returned results.

    Args:
        search_term (str): The term to search for in STIX core objects.
        n_days (int, optional): The number of previous days to search for STIX core objects. Defaults to 30.
        limit (int, optional): The maximum number of results to return. Defaults to 100. Maximum 1,000.

    Returns:
        List[dict]: A list of dictionaries with relevant STIX core object keys.
                    Not all entries in the dictionary will have all the keys.
    """
    filters = {
        "mode": "within",
        "filters": [{"key": "original_creation", "values": [f"now-{n_days}d", "now"]}],
    }
    search_results = client.report.list(search=search_term, filter=filters, first=limit)
    retain_keys = ['name', 'last_seen', 'url', 'description', 'externalReferences']
    reports = _postprocess_result(search_results, keys=retain_keys)
    

    return reports


def get_url_html(url: str) -> str:
    """
    Fetches the HTML content of a given URL.

    Args:
        url (str): The URL to fetch the HTML content from.

    Returns:
        str: The HTML content of the URL if the request is successful, otherwise "Site not valid".
    """
    response = requests.get(url)
    if response.status_code == 200:
        return response.text
    else:
        return "Site not valid"
    

cti_tools = [
    get_opencti_systems,
    get_opencti_notes,
    get_opencti_observables,
    get_opencti_campaigns,
    get_opencti_malwares,
    get_opencti_tools,
    get_opencti_vulnerabilities,
    get_opencti_attack_patterns,
    get_opencti_courses_of_action,
    get_opencti_reports,
    get_url_html,
    get_opencti_intrusion_sets
]