"""Configuration loader — reads env vars, .env files, and YAML config."""

import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

# Load .env file from project root
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(_PROJECT_ROOT / ".env")

CONFIG_DIR = _PROJECT_ROOT / "config"


def get_env(key: str, default: str | None = None) -> str:
    """Get an environment variable or raise if not set and no default."""
    value = os.environ.get(key, default)
    if value is None:
        raise ValueError(f"Environment variable '{key}' is required but not set.")
    return value


def load_yaml(filename: str) -> dict[str, Any]:
    """Load a YAML config file from the config directory."""
    path = CONFIG_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_prompt(prompt_file: str) -> str:
    """Load a markdown prompt file from config/prompts/."""
    path = CONFIG_DIR / "prompts" / prompt_file
    if not path.exists():
        raise FileNotFoundError(f"Prompt file not found: {path}")
    return path.read_text(encoding="utf-8").strip()


def get_agents_config() -> list[dict[str, Any]]:
    """Load agent definitions from agents.yaml."""
    data = load_yaml("agents.yaml")
    return data.get("agents", [])


def get_workflow_config() -> dict[str, Any]:
    """Load workflow settings from workflow.yaml."""
    return load_yaml("workflow.yaml")


def get_azure_openai_endpoint() -> str:
    return get_env("AZURE_OPENAI_ENDPOINT")


def get_azure_openai_api_version() -> str:
    return get_env("AZURE_OPENAI_API_VERSION", "2024-12-01-preview")


def get_azure_openai_chat_deployment() -> str:
    return get_env("AZURE_OPENAI_CHAT_DEPLOYMENT_NAME", "gpt-4o")


def get_azure_openai_responses_deployment() -> str:
    return get_env("AZURE_OPENAI_RESPONSES_DEPLOYMENT_NAME", "gpt-4o")


def get_app_insights_connection_string() -> str | None:
    """Return App Insights connection string, or None if not configured."""
    return os.environ.get("APPLICATIONINSIGHTS_CONNECTION_STRING")


def get_devui_host() -> str:
    return get_env("DEVUI_HOST", "127.0.0.1")


def get_devui_port() -> int:
    return int(get_env("DEVUI_PORT", "8080"))
