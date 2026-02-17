"""Agent factory — creates Agent instances from YAML configuration."""

from typing import Any

from agent_framework import Agent
from agent_framework.azure import AzureOpenAIChatClient, AzureOpenAIResponsesClient

from src.config import (
    get_agents_config,
    get_azure_openai_api_version,
    get_azure_openai_chat_deployment,
    get_azure_openai_endpoint,
    get_azure_openai_responses_deployment,
    load_prompt,
    load_yaml,
)
from src.credential import get_credential


def _create_chat_client(model: str | None = None) -> AzureOpenAIChatClient:
    """Create an Azure OpenAI chat client."""
    return AzureOpenAIChatClient(
        endpoint=get_azure_openai_endpoint(),
        deployment_name=model or get_azure_openai_chat_deployment(),
        api_version=get_azure_openai_api_version(),
        credential=get_credential(),
    )


def _create_responses_client(model: str | None = None) -> AzureOpenAIResponsesClient:
    """Create an Azure OpenAI Responses client (supports code interpreter)."""
    return AzureOpenAIResponsesClient(
        endpoint=get_azure_openai_endpoint(),
        deployment_name=model or get_azure_openai_responses_deployment(),
        api_version=get_azure_openai_api_version(),
        credential=get_credential(),
    )


def _build_tools(agent_config: dict[str, Any], responses_client: AzureOpenAIResponsesClient | None = None) -> list | None:
    """Build tool list from agent config."""
    tool_names = agent_config.get("tools", [])
    if not tool_names:
        return None

    tools = []
    for tool_name in tool_names:
        if tool_name == "code_interpreter" and responses_client:
            tools.extend(responses_client.get_code_interpreter_tool())
    return tools or None


def create_agent(agent_config: dict[str, Any]) -> Agent:
    """Create a single Agent from its YAML config entry."""
    client_type = agent_config.get("client_type", "chat")
    model = agent_config.get("model")
    instructions = load_prompt(agent_config["prompt_file"])

    tools = None
    if client_type == "responses":
        client = _create_responses_client(model)
        tools = _build_tools(agent_config, client)
    else:
        client = _create_chat_client(model)

    return Agent(
        name=agent_config["name"],
        description=agent_config.get("description", ""),
        instructions=instructions,
        client=client,
        tools=tools,
    )


def create_all_agents() -> list[Agent]:
    """Create all participant agents from agents.yaml."""
    configs = get_agents_config()
    return [create_agent(cfg) for cfg in configs]


def create_manager_agent() -> Agent:
    """Create the Magentic manager agent from agents.yaml."""
    data = load_yaml("agents.yaml")
    manager_config = data.get("manager", {})

    instructions = load_prompt(manager_config.get("prompt_file", "manager.md"))
    model = manager_config.get("model")

    return Agent(
        name=manager_config.get("name", "MagenticManager"),
        description=manager_config.get("description", "Orchestrator"),
        instructions=instructions,
        client=_create_chat_client(model),
    )
