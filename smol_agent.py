import os
from smolagents import CodeAgent, OpenAIServerModel, WebSearchTool, LogLevel, tool, GradioUI, InferenceClientModel

from tools import opencti_tools

import dotenv
dotenv.load_dotenv()


llm_model = OpenAIServerModel(
    # model_id="Qwen/Qwen3-235B-A22B-fp8-tput",
    model_id="Qwen/Qwen2.5-Coder-32B-Instruct",
    api_base="https://api.together.xyz/v1/", 
    api_key=os.environ["TOGETHER_API_KEY"],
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