"""Tests for S06 (LLM call via OpenRouter)."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.config import LLMConfig
from src.llm import call_llm


@pytest.mark.asyncio
async def test_s06_call_llm_sends_correct_request():
    """S06: Verify the LLM call sends correct headers and payload."""
    config = LLMConfig(
        api_base_url="https://openrouter.ai/api/v1",
        api_key="test-key",
        model_name="meta-llama/llama-3.1-8b-instruct:free",
    )

    # Use MagicMock for response since httpx.Response.json() and raise_for_status() are sync
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "test response"}}]
    }

    with patch("src.llm.httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.post.return_value = mock_response
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client_cls.return_value = mock_client

        result = await call_llm(config, "test prompt")

        assert result == "test response"
        mock_client.post.assert_called_once()
        call_args = mock_client.post.call_args
        assert "Bearer test-key" in str(call_args)


@pytest.mark.asyncio
async def test_s06_call_llm_with_system_prompt():
    """S06: Verify system prompt is included when provided."""
    config = LLMConfig(
        api_base_url="https://openrouter.ai/api/v1",
        api_key="test-key",
        model_name="test-model:free",
    )

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "choices": [{"message": {"content": "response"}}]
    }

    with patch("src.llm.httpx.AsyncClient") as mock_client_cls:
        mock_client = AsyncMock()
        mock_client.post.return_value = mock_response
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=False)
        mock_client_cls.return_value = mock_client

        await call_llm(config, "user msg", system_prompt="sys msg")

        call_args = mock_client.post.call_args
        payload = call_args.kwargs.get("json") or call_args[1].get("json")
        messages = payload["messages"]
        assert len(messages) == 2
        assert messages[0]["role"] == "system"
        assert messages[0]["content"] == "sys msg"
