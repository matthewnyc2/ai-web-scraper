"""Orchestrates the full scrape pipeline from ScrapeQuery to ScrapeResult."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime

from src.config import load_llm_config, load_proxy_config
from src.dedup import deduplicate_records, get_unique_records
from src.extractor import TabularRecord, extract_records
from src.llm import call_llm
from src.output import ScrapeResult, assemble_result, write_csv, write_json
from src.proxy import (
    ProxyServer,
    fetch_custom_service,
    fetch_public_proxies,
    health_check_proxies,
    read_custom_list,
    select_proxy,
)
from src.scraper import PageContent, fetch_page
from src.search import SearchQuery, TargetURL, execute_google_search, generate_search_queries
from src.useragent import select_ua


@dataclass
class ScrapeQuery:
    query_id: str
    raw_text: str
    created_at: datetime
    status: str = "pending"  # pending | searching | scraping | extracting | complete | failed


async def run_pipeline(raw_text: str) -> tuple[ScrapeQuery, ScrapeResult, list[TabularRecord]]:
    """Execute the full scraping pipeline for a given query string.

    Returns (ScrapeQuery, ScrapeResult, unique_records).
    """
    # Create the ScrapeQuery entity (S07/S08)
    query = ScrapeQuery(
        query_id=str(uuid.uuid4()),
        raw_text=raw_text,
        created_at=datetime.now(),
        status="pending",
    )

    try:
        # S05: Load LLM config
        llm_config = load_llm_config()

        # S11: Load proxy config
        proxy_config = load_proxy_config()

        # S09: Generate search queries
        query.status = "searching"
        search_queries = await generate_search_queries(llm_config, raw_text, query.query_id)

        # S10: Execute Google search
        target_urls = await execute_google_search(search_queries)

        if not target_urls:
            query.status = "failed"
            raise RuntimeError("No target URLs found from search")

        # S12/S13/S14: Get proxies based on mode
        proxies: list[ProxyServer] = []
        if proxy_config.mode == "public":
            proxies = await fetch_public_proxies()
        elif proxy_config.mode == "custom_list" and proxy_config.custom_list_path:
            proxies = read_custom_list(proxy_config.custom_list_path)
        elif proxy_config.mode == "custom_service" and proxy_config.custom_service_url:
            proxies = await fetch_custom_service(proxy_config.custom_service_url)

        # S15: Health check proxies (skip if empty -- will use direct connection)
        alive_proxies: list[ProxyServer] = []
        if proxies:
            alive_proxies = await health_check_proxies(proxies[:20], timeout=5.0)

        # S19: Fetch pages with Playwright
        query.status = "scraping"
        all_records: list[TabularRecord] = []
        last_proxy: str | None = None
        last_ua: str | None = None

        for target in target_urls[:10]:  # Limit to 10 URLs
            # S16: Select proxy
            proxy = select_proxy(alive_proxies, proxy_config.rotation_strategy, last_proxy) if alive_proxies else None
            proxy_addr = proxy.address if proxy else None
            last_proxy = proxy_addr

            # S18: Select user agent
            ua = select_ua(last_ua)
            last_ua = ua.value

            # Fetch the page
            page_content = await fetch_page(target, proxy_addr, ua.value)

            if page_content:
                # S21: Extract records
                query.status = "extracting"
                records = await extract_records(llm_config, page_content, raw_text)
                all_records.extend(records)

        # S22: Deduplicate
        deduplicate_records(all_records)
        unique = get_unique_records(all_records)

        # S23: Write JSON
        json_path = write_json(unique, query.query_id)

        # S24: Write CSV
        csv_path = write_csv(unique, query.query_id)

        # S25: Assemble result
        result = assemble_result(query.query_id, all_records, unique, json_path, csv_path, target_urls)
        query.status = "complete"

        return query, result, unique

    except Exception as e:
        query.status = "failed"
        raise
