import os
from smolagents import CodeAgent, OpenAIServerModel, LiteLLMModel, WebSearchTool, LogLevel, tool, GradioUI, InferenceClientModel

from tools import opencti_tools

import dotenv
dotenv.load_dotenv()

def flush_memory():
    # TODO: Write a memory management callback
    pass

llm_model = OpenAIServerModel(
    model_id="deepseek/deepseek-r1-0528:free",
    api_base="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
    temperature=0.01, 
    max_tokens=50000
)


agent = CodeAgent(
    model=llm_model,
    tools=[tool(t) for t in opencti_tools],
    verbosity_level=LogLevel.DEBUG,
    # add_base_tools=True,
    # planning_interval=3,
)

if __name__ == "__main__":  
    GradioUI(agent).launch(share=False)