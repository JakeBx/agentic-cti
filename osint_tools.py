import os
import requests
import json
from typing import List, Dict, Any

import nvdlib
from OTXv2 import OTXv2
from OTXv2 import IndicatorTypes


def search_cves(keywords: str) -> List[dict]:
    """
    Searches for CVEs using a keyword search.

    Args:
        keywords (str): The keywords to search for.

    Returns:
        List[dict]: A list of CVEs matching the search criteria.
    """
    return nvdlib.searchCVE(keywordSearch=keywords)


def get_cve(cve_id: str) -> dict:
    """
    Retrieves a specific CVE by its ID.

    Args:
        cve_id (str): The CVE ID to retrieve (e.g., 'CVE-2021-26855').

    Returns:
        dict: The CVE details, or an empty dict if not found.
    """
    cve = nvdlib.searchCVE(cveId=cve_id)
    return cve[0] if cve else {}


def get_all_exploited_vulnerabilities() -> List[dict]:
    """
    Retrieves the CISA list of Known Exploited Vulnerabilities.
    The dict keys are: 'cveID', 'cwes', 'dateAdded', 'dueDate', 
    'knownRansomwareCampaignUse', 'notes', 'product', 'requiredAction', 
    'shortDescription', 'vendorProject', 'vulnerabilityName'.

    Returns:
        List[dict]: A list of dictionaries, each representing a known exploited vulnerability.
    """
    res = requests.get("https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json")
    res.raise_for_status()
    known_vulnerabilities = json.loads(res.text)

    return known_vulnerabilities["vulnerabilities"]


def vulnerabilities_keyword_filter(keywords: str) -> List[dict]:
    """
    Filters the CISA Known Exploited Vulnerabilities list based on keywords.
    The search is performed across 'cveID', 'notes', 'product', 
    'shortDescription', 'vendorProject', and 'vulnerabilityName'.

    Args:
        keywords (str): The keywords to search for (case-insensitive).

    Returns:
        List[dict]: A list of vulnerabilities that match the keywords.
    """
    all_vulnerabilities = get_all_exploited_vulnerabilities()
    search_keywords = keywords.lower().split()
    
    filtered_vulnerabilities = []
    for vuln in all_vulnerabilities:
        search_text = " ".join(
            str(vuln.get(key, '')) for key in 
            ['cveID', 'notes', 'product', 'shortDescription', 'vendorProject', 'vulnerabilityName']
        ).lower()
        
        if all(keyword in search_text for keyword in search_keywords):
            filtered_vulnerabilities.append(vuln)
            
    return filtered_vulnerabilities


def search_indicator(search_term: str, indicator_type: str) -> dict:
    """
    Searches for an indicator in AlienVault Open Threat Exchange.

    Open Threat Exchange (OTX) is a crowd-sourced computer-security platform.
    It has more than 180,000 participants in 140 countries who share more than 19 million potential threats daily.
    
    Args:
        search_term (str): The indicator to search for (e.g., a domain, IP, or hash).
        indicator_type (str): The type of indicator. Valid types include:
            'IPv4', 'IPv6', 'domain', 'hostname', 'email', 'URL', 'URI',
            'FileHash-MD5', 'FileHash-SHA1', 'FileHash-SHA256', 'FileHash-PEHASH',
            'FileHash-IMPHASH', 'CIDR', 'FilePath', 'Mutex', 'CVE'.

    Returns:
        dict: The indicator details from AlienVault OTX.
    """
    otx = OTXv2(os.environ["ALIENVAULT_API_KEY"])
    
    try:
        indicator_type_enum = getattr(IndicatorTypes, indicator_type)
    except AttributeError:
        raise ValueError(f"Invalid indicator type: {indicator_type}")

    return otx.get_indicator_details_full(indicator_type_enum, search_term)


osint_tools = [search_cves, get_cve, get_all_exploited_vulnerabilities, vulnerabilities_keyword_filter, search_indicator]
