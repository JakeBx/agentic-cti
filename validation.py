import os
import dotenv
from datetime import datetime as dt
import json
import logging

import hydra
from omegaconf import DictConfig, OmegaConf

from smolagents import CodeAgent, OpenAIServerModel, WikipediaSearchTool, tool, LogLevel
from opencti_tools import opencti_tools
from osint_tools import osint_tools
from smol_agent import todays_date

dotenv.load_dotenv()

def get_tasks(filename="task.txt"):
    """Reads tasks from a file, one task per line."""
    with open(filename, "r") as f:
        return [line.strip() for line in f if line.strip()]

def create_llm_model(model_id: str, api_key: str, api_base: str = "https://openrouter.ai/api/v1") -> OpenAIServerModel:
    """Creates an instance of OpenAIServerModel."""
    return OpenAIServerModel(
        model_id=model_id,
        api_base=api_base,
        api_key=api_key,
        temperature=0.01,
        max_tokens=10_000,
    )

def get_agent_tools(tool_names: list[str] | str) -> list:
    """Gets the tool instances from their names."""
    if isinstance(tool_names, str):
        tool_names = [tool_names] if tool_names != "none" else []

    tools = []
    for name in tool_names:
        if name == "opencti":
            tools.extend([tool(t) for t in opencti_tools])
        elif name == "osint":
            tools.extend([tool(t) for t in osint_tools])
        elif name == "wikipedia":
            tools.append(WikipediaSearchTool())
        elif name == "todays_date":
            tools.append(todays_date)
        else:
            raise ValueError(f"Unknown tool name: {name}")
    return tools

def create_agent(cfg: DictConfig, model: OpenAIServerModel):
    """Creates an agent instance based on the hydra configuration."""
    # Look up the agent configuration from the library using the agent_name
    agent_cfg = cfg.agent_lib[cfg.agent_name]
    agent_type = agent_cfg.type

    if agent_type == "simple":
        blueprint = cfg.agent_definitions[agent_cfg.blueprint]
        return CodeAgent(
            model=model,
            tools=get_agent_tools(blueprint.tools),
            verbosity_level=LogLevel.DEBUG,
            name=blueprint.name,
            description=blueprint.description,
        )
    elif agent_type == "all_in_one":
        return CodeAgent(
            model=model,
            tools=get_agent_tools(["opencti", "osint", "wikipedia", "todays_date"]),
            verbosity_level=LogLevel.DEBUG,
            planning_interval=3,
            name="all_task_agent",
        )
    elif agent_type == "managing":
        managed_agents = []
        for agent_key in agent_cfg.managed_agents:
            blueprint = cfg.agent_definitions[agent_key]
            managed_agent = CodeAgent(
                model=model,
                tools=get_agent_tools(blueprint.tools),
                verbosity_level=LogLevel.DEBUG,
                name=blueprint.name,
                description=blueprint.description,
            )
            managed_agents.append(managed_agent)

        return CodeAgent(
            model=model,
            tools=[todays_date],
            verbosity_level=LogLevel.DEBUG,
            planning_interval=3,
            managed_agents=managed_agents,
            name="managing_agent",
        )
    else:
        raise ValueError(f"Unknown agent type: {agent_type}")

@hydra.main(version_base=None, config_path="conf", config_name="config")
def run_validation(cfg: DictConfig):
    """
    Main function to run the validation script.
    It sets up configurations from hydra, creates agents, and runs tasks.
    """
    try:
        api_key = cfg.api_key
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY environment variable not set or passed in config.")

        tasks = get_tasks(cfg.task_file)

        # Look up the model and agent configurations from the libraries
        model_cfg = cfg.model_lib[cfg.model_name]
        
        logging.info(f"--- Starting run for Model: {model_cfg.id}, Agent: {cfg.agent_name} ---")

        model = create_llm_model(model_cfg.id, api_key)
        agent = create_agent(cfg, model)
        
        for i, task in enumerate(tasks):
            fn = f"{i}-{cfg.model_name}-{agent.name}.json"
            if fn in os.listdir("reslults"):
                logging.info(f"task prevoiously complete: {fn}")
                continue
            
            logging.info(f"--- Running task {i+1}/{len(tasks)} ---")
            logging.info(f"Task: {task}")
            
            result = agent.run(task)
            output = {
                "model": cfg.model_name,
                "agent": agent.name,
                "task": task,
                "result": result
            }
            with open(f"reslults/{i}-{cfg.model_name}-{agent.name}.json", "w") as file:
                json.dump(output, file, indent=4)

            agent.memory.reset()

        logging.info("--- Validation run finished ---")

        return "Complete"
    except:
        return "Incomplete"


if __name__ == "__main__":
    run_validation()