import os
from smolagents import CodeAgent, OpenAIServerModel, WebSearchTool, LogLevel, tool

from tools import (
    todays_date,
    get_opencti_systems,
    get_opencti_entities,
    get_opencti_notes,
    get_opencti_observables,
    get_opencti_campaigns,
    get_opencti_malwares,
    get_opencti_tools,
    get_opencti_vulnerabilities,
    get_opencti_attack_patterns,
    get_opencti_courses_of_action,
    search_opencti_reports,
    get_url_html
)

import dotenv
dotenv.load_dotenv()


llm_model = OpenAIServerModel(
    model_id="Qwen/Qwen3-235B-A22B-fp8-tput",
    api_base="https://api.together.xyz/v1/", # Leave this blank to query OpenAI servers.
    api_key=os.environ["TOGETHER_API_KEY"], # Switch to the API key for the server you're targeting.
)

# List of tools the agent can use
# tools = [query_opencti_malware, query_opencti_reports, query_opencti_indicators, query_opencti_vulnerabilities, todays_date, WebSearchTool()]
avaialable_tools = [todays_date,
    get_opencti_systems,
    get_opencti_entities,
    get_opencti_notes,
    get_opencti_observables,
    get_opencti_campaigns,
    get_opencti_malwares,
    get_opencti_tools,
    get_opencti_vulnerabilities,
    get_opencti_attack_patterns,
    get_opencti_courses_of_action,
    search_opencti_reports,
    get_url_html
]

agent = CodeAgent(
    model=llm_model,
    tools=[tool(t) for t in avaialable_tools],
    verbosity_level=LogLevel.DEBUG,
)

if __name__ == "__main__":
    user_request = "Of the systems I am running, what have had threat intelligence reported on them in the last 30 days? Provide a summary of what was reported and assess the criticality of the potential vulnerabilities. Write a one page report in markdown format."
    response = agent.run(user_request)
    
    print("\n--- Agent Response ---")
    print(response)
    print("--- End of Response ---")
