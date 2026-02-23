import os
import dotenv
from smolagents import CodeAgent, LiteLLMModel
from tools.osint_tools import (
    search_cves,
    get_cve,
    get_all_exploited_vulnerabilities,
    vulnerabilities_keyword_filter,
    search_indicator
)

# Load environment variables
dotenv.load_dotenv()

# Configure the model using LiteLLMModel for OpenRouter integration
model = LiteLLMModel(
    model_id="openrouter/google/gemma-3-27b-it:free",
    api_base="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

# Create the OSINT agent with available tools
osint_agent = CodeAgent(
    tools=[
        search_cves,
        get_cve,
        # get_all_exploited_vulnerabilities,  # Commented out as in original
        vulnerabilities_keyword_filter,
        search_indicator
    ],
    model=model,
    name="OSINTInvestigator",
    description="OSINT analyst investigating cybersecurity threats using available tools"
)

# Test task
task = "What are the top 10 known exploited vulnerabilities from the past 10 days?"
result = osint_agent.run(task)
print(result)