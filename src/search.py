"""S09: LLM generates SearchQuery values. S10: Execute Google search."""

from __future__ import annotations

import json
import re
import uuid
from dataclasses import dataclass, field

import httpx

from src.config import LLMConfig
from src.llm import call_llm


@dataclass
class SearchQuery:
    search_text: str
    source_scrape_query_id: str


@dataclass
class TargetURL:
    url: str
    source_search_query: str
    scrape_status: str = "pending"  # pending | in_progress | success | failed
    error_message: str | None = None


async def generate_search_queries(config: LLMConfig, raw_text: str, query_id: str) -> list[SearchQuery]:
    """S09: Use the LLM to generate Google search queries from the user's natural language request."""
    prompt = (
        f"Given this data collection request: \"{raw_text}\"\n\n"
        "Generate 2-3 Google search queries that would find web pages containing this data. "
        "Return ONLY a JSON array of strings, nothing else. Example: [\"query 1\", \"query 2\"]"
    )
    response = await call_llm(config, prompt)

    # Parse JSON array from response
    queries: list[str] = []
    try:
        # Try to find JSON array in response
        match = re.search(r'\[.*?\]', response, re.DOTALL)
        if match:
            queries = json.loads(match.group())
    except (json.JSONDecodeError, TypeError):
        pass

    # Fallback: split by newlines and clean
    if not queries:
        for line in response.strip().splitlines():
            line = line.strip().strip('"').strip("'").strip("-").strip("*").strip()
            if line and len(line) > 5:
                queries.append(line)

    # Ensure we have at least one query
    if not queries:
        queries = [raw_text]

    return [SearchQuery(search_text=q, source_scrape_query_id=query_id) for q in queries[:5]]


async def execute_google_search(search_queries: list[SearchQuery], max_results_per_query: int = 5) -> list[TargetURL]:
    """S10: Execute Google search for each SearchQuery and collect result URLs."""
    all_urls: list[TargetURL] = []
    seen_urls: set[str] = set()

    for sq in search_queries:
        try:
            # Use Google search via HTTP
            urls = await _google_search_http(sq.search_text, max_results_per_query)
            for url in urls:
                if url not in seen_urls:
                    seen_urls.add(url)
                    all_urls.append(TargetURL(url=url, source_search_query=sq.search_text))
        except Exception:
            continue

    return all_urls


async def _google_search_http(query: str, num_results: int = 5) -> list[str]:
    """Perform a Google search via HTTP and extract result URLs."""
    urls: list[str] = []
    search_url = "https://www.google.com/search"
    params = {"q": query, "num": num_results}
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    }

    async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
        resp = await client.get(search_url, params=params, headers=headers)
        if resp.status_code == 200:
            # Extract URLs from Google search results HTML
            # Look for URLs in href attributes pointing to external sites
            pattern = r'href="(https?://(?!www\.google\.|webcache\.|translate\.google\.)[^\s"]+)"'
            matches = re.findall(pattern, resp.text)
            for match in matches:
                # Filter out Google-internal URLs
                if "google.com" not in match and match.startswith("http"):
                    clean = match.split("&amp;")[0].split("&sa=")[0]
                    if clean not in urls:
                        urls.append(clean)
                        if len(urls) >= num_results:
                            break

    return urls
