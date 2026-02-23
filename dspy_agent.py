import dspy
import os
from tools.osint_tools import (
    search_cves,
    get_cve,
    get_all_exploited_vulnerabilities,
    vulnerabilities_keyword_filter,
    search_indicator
)

import dotenv
dotenv.load_dotenv()

class OSINTInvestigator(dspy.Signature):
    """OSINT analyst investigating cybersecurity threats using available tools"""
    
    user_query: str = dspy.InputField()
    investigation_result: str = dspy.OutputField(
        desc="Comprehensive findings including CVEs, IOCs, and mitigation strategies"
    )

osint_agent = dspy.ReAct(
    OSINTInvestigator,
    tools=[
        search_cves,
        get_cve,
        # get_all_exploited_vulnerabilities,
        vulnerabilities_keyword_filter,
        search_indicator
    ]
)
lm = dspy.LM(
    model="openrouter/google/gemma-3-27b-it:free",
    api_base="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)
dspy.configure(lm=lm)

# task = input("Task: ")
task = "What are the top 10 known exploited vulnerabilities from the past 10 days?"
output = osint_agent(user_request=task)
print(output)

