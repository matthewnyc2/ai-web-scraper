"""Tests for S21 (LLM extracts TabularRecords from PageContent)."""

from datetime import datetime
from unittest.mock import AsyncMock, patch

import pytest

from src.config import LLMConfig
from src.extractor import TabularRecord, extract_records
from src.scraper import PageContent


@pytest.mark.asyncio
async def test_s21_extract_records():
    """S21: LLM extracts structured records from page content."""
    config = LLMConfig(
        api_base_url="https://openrouter.ai/api/v1",
        api_key="test-key",
        model_name="test-model:free",
    )
    page = PageContent(
        source_url="https://example.com",
        html="<html>test</html>",
        text="Company A, $10/mo\nCompany B, $20/mo",
        proxy_used="direct",
        user_agent_used="test-ua",
        retrieved_at=datetime.now(),
    )

    with patch("src.extractor.call_llm", new_callable=AsyncMock) as mock_llm:
        mock_llm.return_value = '[{"name": "Company A", "price": "$10/mo"}, {"name": "Company B", "price": "$20/mo"}]'
        records = await extract_records(config, page, "companies with pricing")

        assert len(records) == 2
        assert records[0].fields["name"] == "Company A"
        assert records[0].fields["price"] == "$10/mo"
        assert records[0].source_url == "https://example.com"
        assert records[0].is_duplicate is False


@pytest.mark.asyncio
async def test_s21_empty_extraction():
    """S21: Returns empty list when no relevant data found."""
    config = LLMConfig(
        api_base_url="https://openrouter.ai/api/v1",
        api_key="test-key",
        model_name="test-model:free",
    )
    page = PageContent(
        source_url="https://example.com",
        html="<html></html>",
        text="Nothing relevant here",
        proxy_used="direct",
        user_agent_used="test-ua",
        retrieved_at=datetime.now(),
    )

    with patch("src.extractor.call_llm", new_callable=AsyncMock) as mock_llm:
        mock_llm.return_value = "[]"
        records = await extract_records(config, page, "some query")
        assert records == []
