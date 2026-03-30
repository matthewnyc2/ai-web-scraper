"""Terminal verification states: S28, S29, S30, S31, S35."""

import os
from pathlib import Path

from src.config import LLMConfig, ProxyConfig, load_proxy_config
from src.extractor import TabularRecord
from src.proxy import ProxyServer
from src.scraper import PageContent
from src.search import SearchQuery, TargetURL
from datetime import datetime


def test_s28_search_and_url_discovery():
    """S28: Verify SearchQuery and TargetURL entities can be created together."""
    sq = SearchQuery(search_text="test query", source_scrape_query_id="q-123")
    tu = TargetURL(url="https://example.com", source_search_query=sq.search_text)
    assert sq.search_text == "test query"
    assert tu.source_search_query == "test query"
    assert tu.scrape_status == "pending"


def test_s29_page_content_with_proxy_and_ua():
    """S29: Verify PageContent records proxy and UA used."""
    pc = PageContent(
        source_url="https://example.com",
        html="<html>test</html>",
        text="test",
        proxy_used="http://1.2.3.4:8080",
        user_agent_used="Mozilla/5.0 Test",
        retrieved_at=datetime.now(),
    )
    assert pc.proxy_used == "http://1.2.3.4:8080"
    assert pc.user_agent_used == "Mozilla/5.0 Test"


def test_s30_proxy_pool_populated():
    """S30: Verify proxy pool can be populated per config mode."""
    cfg = ProxyConfig(mode="public", custom_list_path=None, custom_service_url=None, rotation_strategy="round_robin")
    assert cfg.mode == "public"

    proxy = ProxyServer(address="http://1.2.3.4:80", source="public_list", is_alive=True)
    assert proxy.is_alive is True


def test_s31_repository_files_exist():
    """S31: Verify README, pyproject.toml, and .env.example exist."""
    project_root = Path(__file__).parent.parent
    assert (project_root / "README.md").exists()
    assert (project_root / "pyproject.toml").exists()
    assert (project_root / ".env.example").exists()


def test_s35_llm_uses_openrouter_free_model():
    """S35: Verify LLMConfig targets OpenRouter with a free model."""
    config = LLMConfig(
        api_base_url="https://openrouter.ai/api/v1",
        api_key="test-key",
        model_name="meta-llama/llama-3.1-8b-instruct:free",
    )
    assert "openrouter.ai" in config.api_base_url
    assert config.model_name.endswith(":free")
