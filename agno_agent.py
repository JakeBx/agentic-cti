import os
from datetime import datetime as dt

import dotenv

from agno.agent import Agent
from agno.models.together import Together
from agno.models.openai import OpenAILike
from agno.tools.reasoning import ReasoningTools
from agno.tools.thinking import ThinkingTools
from agno.tools.crawl4ai import Crawl4aiTools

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


dotenv.load_dotenv()
    

if __name__ == "__main__":
    model = Together(
        id="Qwen/Qwen3-235B-A22B-fp8-tput", 
        api_key=os.environ["TOGETHER_API_KEY"]
    )
    agent = Agent(
        model=model,
        tools=[
            ThinkingTools(add_instructions=True),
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
        ],
        instructions=[
            "You are an expert threat intelligence analysts"
            "You are an expert in using the OpenCTI cyber threat intelligence platform",
            "Answer concisely",
            "If you are provided URLs from opencti review the webpage",
            "Use markdown for formatting",
        ],
    )

    agent.print_response(
        "Of the systems I am running, what have had threat intelligence reported on them in the last 30 days?",
        stream=True,
        show_tool_calls=True,
        show_full_reasoning=True,
        stream_intermediate_steps=True,
    )