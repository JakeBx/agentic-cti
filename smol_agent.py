import os
from smolagents import CodeAgent, OpenAIServerModel, LiteLLMModel, WebSearchTool, VisitWebpageTool, WikipediaSearchTool, LogLevel, tool, GradioUI, InferenceClientModel

from opencti_tools import opencti_tools
from osint_tools import osint_tools

import dotenv
dotenv.load_dotenv()

def flush_memory():
    # TODO: Write a memory management callback
    pass

llm_model = OpenAIServerModel(
    model_id="deepseek/deepseek-r1-0528",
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
    description="Can search OpenCTI data for threat intelligence data."
)

osint_agent = CodeAgent(
    model=llm_model,
    tools=[tool(t) for t in osint_tools],
    verbosity_level=LogLevel.DEBUG,
    name="Open_Source_Threat_Intelligence_Agent",
    description="Can search various source for vulnerabilities, exploitations and critical vulnerabilities exploits"
)

open_source_agent = CodeAgent(
    model=llm_model,
    verbosity_level=LogLevel.DEBUG,
    tools=[WikipediaSearchTool(), VisitWebpageTool()],
    name="internet_source_agent",
    description="This agent can search wikipedia and visit webpages."
)

task_refinement_agent = CodeAgent(
    model=llm_model,
    verbosity_level=LogLevel.DEBUG,
    tools=[],
    name="refine_task",
    description="Can consider refining the task provided"
)

managing_agent = CodeAgent(
    model=llm_model,
    tools=[],
    verbosity_level=LogLevel.DEBUG,
    managed_agents=[
        opencti_agent, 
        task_refinement_agent,
        osint_agent,
        open_source_agent
    ]
)


if __name__ == "__main__":  
    GradioUI(managing_agent, reset_on_task=True).launch(server_name="0.0.0.0", share=False)