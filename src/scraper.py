"""S19: Playwright fetches PageContent from TargetURL."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from playwright.async_api import async_playwright

from src.search import TargetURL


@dataclass
class PageContent:
    source_url: str
    html: str
    text: str
    proxy_used: str
    user_agent_used: str
    retrieved_at: datetime


async def fetch_page(
    target: TargetURL,
    proxy_address: str | None = None,
    user_agent: str = "",
    timeout_ms: int = 30000,
) -> PageContent | None:
    """S19: Use Playwright to fetch a page, returning PageContent on success."""
    browser_args: dict = {}
    if proxy_address:
        browser_args["proxy"] = {"server": proxy_address}

    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True, **browser_args)
            context = await browser.new_context(user_agent=user_agent if user_agent else None)
            page = await context.new_page()

            target.scrape_status = "in_progress"
            await page.goto(target.url, timeout=timeout_ms, wait_until="domcontentloaded")

            html = await page.content()
            text = await page.inner_text("body")

            await browser.close()

            target.scrape_status = "success"
            return PageContent(
                source_url=target.url,
                html=html,
                text=text,
                proxy_used=proxy_address or "direct",
                user_agent_used=user_agent,
                retrieved_at=datetime.now(),
            )
    except Exception as e:
        target.scrape_status = "failed"
        target.error_message = str(e)
        return None
