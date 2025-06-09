import os
from datetime import datetime as dt
from smolagents import CodeAgent, OpenAIServerModel, LiteLLMModel, WebSearchTool, VisitWebpageTool, WikipediaSearchTool, LogLevel, tool, GradioUI, InferenceClientModel

from opencti_tools import opencti_tools
from osint_tools import osint_tools

import dotenv
dotenv.load_dotenv()

def flush_memory():
    # TODO: Write a memory management callback
    pass

@tool
def todays_date() -> str:
    """
    Returns the current date.

    Returns:
        str: Today's date in YYYY-MM-DD format.
    """
    return dt.now().strftime("%Y-%m-%d")


llm_model = OpenAIServerModel(
    # model_id="deepseek/deepseek-r1-0528",
    # model_id="qwen/qwen-2.5-coder-32b-instruct:free",
    model_id="qwen/qwen3-235b-a22b",
    api_base="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
    temperature=0.01, 
    max_tokens=10_000
)


opencti_agent = CodeAgent(
    model=llm_model,
    tools=[tool(t) for t in opencti_tools],
    verbosity_level=LogLevel.DEBUG,
    name="OpenCTI_search",
    description="Can search OpenCTI data for threat intelligence data. OpenCTI holds cyber threat intelligence knowledge and observables. It has been created in order to structure, store, organize and visualize technical and non-technical information about cyber threats."
)

osint_agent = CodeAgent(
    model=llm_model,
    tools=[tool(t) for t in osint_tools],
    verbosity_level=LogLevel.DEBUG,
    name="Open_Source_Threat_Intelligence_Agent",
    description="Can search various source for vulnerabilities, exploitations and critical vulnerabilities exploits against NIST CVEs, CISA Known exploits, and Open Threat Intelligence holdings"
)

wikipedia_agent = CodeAgent(
    model=llm_model,
    verbosity_level=LogLevel.DEBUG,
    tools=[WikipediaSearchTool()],
    name="wikipedia_agent",
    description="This agent can search wikipedia."
)

task_refinement_agent = CodeAgent(
    model=llm_model,
    verbosity_level=LogLevel.DEBUG,
    tools=[],
    name="refine_task",
    description="Can consider refining the task provided"
)

all_task_agent = CodeAgent(
    model=llm_model,
    tools=[todays_date,WikipediaSearchTool()]+[tool(t) for t in osint_tools]+[tool(t) for t in opencti_tools],
    verbosity_level=LogLevel.DEBUG,
    planning_interval=3,
)


simple_agents = {
    "opencti": opencti_agent,
    "osint": osint_agent,
    "wikipedia": wikipedia_agent,
    "refine_task": task_refinement_agent,
    "all_task": all_task_agent
}


managing_agent = CodeAgent(
    model=llm_model,
    tools=[todays_date],
    verbosity_level=LogLevel.DEBUG,
    planning_interval=3,
    managed_agents=[
        opencti_agent, 
        task_refinement_agent,
        osint_agent,
        wikipedia_agent
    ]
)


if __name__ == "__main__":  
    GradioUI(managing_agent, reset_on_task=True).launch(server_name="0.0.0.0", share=False, server_port=7861)