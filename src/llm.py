"""S06: Send prompt to LLM via OpenRouter."""

from __future__ import annotations

import httpx

from src.config import LLMConfig


async def call_llm(config: LLMConfig, prompt: str, system_prompt: str = "") -> str:
    """S06: Send a prompt to the LLM via OpenRouter and return the text response."""
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(
            f"{config.api_base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {config.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": config.model_name,
                "messages": messages,
            },
        )
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]
