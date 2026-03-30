"""Tests for S11 (ProxyConfig) and S05 (LLMConfig)."""

import os
from unittest.mock import patch

from src.config import ProxyConfig, load_proxy_config, load_llm_config


def test_s11_default_proxy_config():
    with patch.dict(os.environ, {}, clear=True):
        cfg = load_proxy_config()
        assert cfg.mode == "public"
        assert cfg.rotation_strategy == "round_robin"
        assert cfg.custom_list_path is None
        assert cfg.custom_service_url is None


def test_s11_custom_list_mode():
    env = {"PROXY_MODE": "custom_list", "PROXY_CUSTOM_LIST_PATH": "/tmp/proxies.txt"}
    with patch.dict(os.environ, env, clear=True):
        cfg = load_proxy_config()
        assert cfg.mode == "custom_list"
        assert cfg.custom_list_path == "/tmp/proxies.txt"


def test_s11_custom_service_mode():
    env = {"PROXY_MODE": "custom_service", "PROXY_CUSTOM_SERVICE_URL": "https://api.example.com/proxies"}
    with patch.dict(os.environ, env, clear=True):
        cfg = load_proxy_config()
        assert cfg.mode == "custom_service"
        assert cfg.custom_service_url == "https://api.example.com/proxies"


def test_s11_invalid_mode_defaults_to_public():
    with patch.dict(os.environ, {"PROXY_MODE": "invalid"}, clear=True):
        cfg = load_proxy_config()
        assert cfg.mode == "public"


def test_s11_random_rotation_strategy():
    with patch.dict(os.environ, {"PROXY_ROTATION_STRATEGY": "random"}, clear=True):
        cfg = load_proxy_config()
        assert cfg.rotation_strategy == "random"


def test_s05_load_llm_config():
    env = {"OPENROUTER_API_KEY": "test-key-123"}
    with patch.dict(os.environ, env, clear=True):
        cfg = load_llm_config()
        assert cfg.api_key == "test-key-123"
        assert cfg.api_base_url == "https://openrouter.ai/api/v1"
        assert "free" in cfg.model_name


def test_s05_missing_api_key_raises():
    with patch.dict(os.environ, {}, clear=True):
        try:
            load_llm_config()
            assert False, "Should have raised ValueError"
        except ValueError:
            pass


def test_s34_env_example_exists():
    assert os.path.exists(os.path.join(os.path.dirname(__file__), "..", ".env.example"))
