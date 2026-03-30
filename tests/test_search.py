"""Tests for S09 (search query generation) and S10 (Google search)."""

from unittest.mock import AsyncMock, patch

import pytest

from src.config import LLMConfig
from src.search import SearchQuery, TargetURL, generate_search_queries


@pytest.mark.asyncio
async def test_s09_generates_search_queries():
    """S09: LLM generates search queries from user text."""
    config = LLMConfig(
        api_base_url="https://openrouter.ai/api/v1",
        api_key="test-key",
        model_name="test-model:free",
    )

    with patch("src.search.call_llm", new_callable=AsyncMock) as mock_llm:
        mock_llm.return_value = '["best SaaS companies 2024", "top SaaS pricing comparison"]'
        queries = await generate_search_queries(config, "top SaaS companies with pricing", "test-id")

        assert len(queries) == 2
        assert all(isinstance(q, SearchQuery) for q in queries)
        assert queries[0].search_text == "best SaaS companies 2024"
        assert queries[0].source_scrape_query_id == "test-id"


@pytest.mark.asyncio
async def test_s09_fallback_on_bad_json():
    """S09: Falls back to using raw text when LLM returns bad JSON."""
    config = LLMConfig(
        api_base_url="https://openrouter.ai/api/v1",
        api_key="test-key",
        model_name="test-model:free",
    )

    with patch("src.search.call_llm", new_callable=AsyncMock) as mock_llm:
        mock_llm.return_value = "Here are some queries:\n- SaaS companies list\n- pricing comparison"
        queries = await generate_search_queries(config, "SaaS companies", "test-id")

        assert len(queries) >= 1
        assert all(isinstance(q, SearchQuery) for q in queries)


def test_target_url_default_status():
    """S10: TargetURL starts with pending status."""
    t = TargetURL(url="https://example.com", source_search_query="test query")
    assert t.scrape_status == "pending"
    assert t.error_message is None
