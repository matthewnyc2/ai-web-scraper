"""S05: Load LLMConfig from environment. S11: Determine ProxyConfig.mode."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass
class LLMConfig:
    api_base_url: str
    api_key: str
    model_name: str


@dataclass
class ProxyConfig:
    mode: str  # "public" | "custom_list" | "custom_service"
    custom_list_path: str | None
    custom_service_url: str | None
    rotation_strategy: str  # "round_robin" | "random"


def load_proxy_config() -> ProxyConfig:
    """S11: Read proxy configuration from environment with sensible defaults."""
    mode = os.getenv("PROXY_MODE", "public").lower()
    if mode not in ("public", "custom_list", "custom_service"):
        mode = "public"

    custom_list_path = os.getenv("PROXY_CUSTOM_LIST_PATH")
    custom_service_url = os.getenv("PROXY_CUSTOM_SERVICE_URL")
    rotation_strategy = os.getenv("PROXY_ROTATION_STRATEGY", "round_robin").lower()
    if rotation_strategy not in ("round_robin", "random"):
        rotation_strategy = "round_robin"

    return ProxyConfig(
        mode=mode,
        custom_list_path=custom_list_path,
        custom_service_url=custom_service_url,
        rotation_strategy=rotation_strategy,
    )


def load_llm_config() -> LLMConfig:
    """S05: Load LLM configuration from environment/.env."""
    api_key = os.getenv("OPENROUTER_API_KEY", "")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY environment variable is required")

    return LLMConfig(
        api_base_url=os.getenv("OPENROUTER_API_BASE_URL", "https://openrouter.ai/api/v1"),
        api_key=api_key,
        model_name=os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3.1-8b-instruct:free"),
    )
