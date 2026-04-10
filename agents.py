from typing import Callable

from omegaconf import DictConfig

from smolagents import CodeAgent, OpenAIServerModel, WikipediaSearchTool, tool, LogLevel
from tools import opencti_tools, opencti_write_tools, osint_tools, attack_tools, todays_date


def create_llm_model(model_id: str, api_key: str, api_base: str = "https://openrouter.ai/api/v1") -> OpenAIServerModel:
    """Creates an instance of OpenAIServerModel."""
    return OpenAIServerModel(
        model_id=model_id,
        api_base=api_base,
        api_key=api_key,
        # temperature=0.15,
        max_tokens=10_000,
    )


# Registry: maps a tool-set name to a factory that returns a list of tool instances.
# Adding a new tool group = one dict entry.
_TOOL_REGISTRY: dict[str, Callable[[], list]] = {
    "opencti":       lambda: [tool(t) for t in opencti_tools],
    "opencti_write": lambda: [tool(t) for t in opencti_write_tools],
    "osint":         lambda: [tool(t) for t in osint_tools],
    "attack":        lambda: [tool(t) for t in attack_tools],
    "wikipedia":     lambda: [WikipediaSearchTool()],
    "todays_date":   lambda: [tool(todays_date)],
}


def get_agent_tools(tool_names: list[str] | str) -> list:
    """Gets the tool instances from their names."""
    if isinstance(tool_names, str):
        tool_names = [tool_names] if tool_names != "none" else []

    tools = []
    for name in tool_names:
        factory = _TOOL_REGISTRY.get(name)
        if factory is None:
            raise ValueError(f"Unknown tool name: {name}")
        tools.extend(factory())
    return tools


# ---------------------------------------------------------------------------
# Private builder functions — one per agent type
# ---------------------------------------------------------------------------

def _build_simple(cfg: DictConfig, agent_cfg, model: OpenAIServerModel) -> CodeAgent:
    blueprint = cfg.agent_definitions[agent_cfg.blueprint]
    return CodeAgent(
        model=model,
        tools=get_agent_tools(blueprint.tools),
        verbosity_level=LogLevel.DEBUG,
        name=blueprint.name,
        description=blueprint.description,
    )


def _build_all_in_one(cfg: DictConfig, agent_cfg, model: OpenAIServerModel) -> CodeAgent:
    return CodeAgent(
        model=model,
        tools=get_agent_tools(["opencti", "osint", "wikipedia", "todays_date"]),
        verbosity_level=LogLevel.DEBUG,
        planning_interval=3,
        name="all_task_agent",
    )


def _build_managing(cfg: DictConfig, agent_cfg, model: OpenAIServerModel) -> CodeAgent:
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
        tools=[tool(todays_date)],
        verbosity_level=LogLevel.DEBUG,
        planning_interval=3,
        managed_agents=managed_agents,
        name="managing_agent",
    )


# Registry: adding a new agent type = one dict entry
_BUILDERS: dict[str, Callable] = {
    "simple":      _build_simple,
    "all_in_one":  _build_all_in_one,
    "managing":    _build_managing,
}


def create_agent(cfg: DictConfig, model: OpenAIServerModel) -> CodeAgent:
    """Creates an agent instance based on the hydra configuration."""
    agent_cfg = cfg.agent_lib[cfg.agent_name]
    builder = _BUILDERS.get(agent_cfg.type)
    if builder is None:
        raise ValueError(f"Unknown agent type: {agent_cfg.type}")
    return builder(cfg, agent_cfg, model)

