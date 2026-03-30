"""S12: Public proxies. S13: Custom list. S14: Custom service. S15: Health check. S16: Proxy selector."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import httpx


@dataclass
class ProxyServer:
    address: str
    source: str  # "public_list" | "user_provided"
    is_alive: bool | None = field(default=None)
    last_used_at: datetime | None = field(default=None)


async def fetch_public_proxies() -> list[ProxyServer]:
    """S12: Scrape public proxy list websites for proxy entries."""
    proxies: list[ProxyServer] = []
    url = "https://api.proxyscrape.com/v4/free-proxy-list/get?request=display_proxies&proxy_format=protocolipport&format=text&timeout=5000"
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(url)
            if resp.status_code == 200:
                for line in resp.text.strip().splitlines():
                    line = line.strip()
                    if line and (":" in line):
                        if not line.startswith("http"):
                            line = f"http://{line}"
                        proxies.append(ProxyServer(address=line, source="public_list"))
    except Exception:
        pass

    # Fallback: try free-proxy-list.net via API
    if not proxies:
        try:
            async with httpx.AsyncClient(timeout=15) as client:
                resp = await client.get("https://www.proxy-list.download/api/v1/get?type=http")
                if resp.status_code == 200:
                    for line in resp.text.strip().splitlines():
                        line = line.strip()
                        if line and ":" in line:
                            proxies.append(ProxyServer(address=f"http://{line}", source="public_list"))
        except Exception:
            pass

    return proxies


def read_custom_list(file_path: str) -> list[ProxyServer]:
    """S13: Read proxy entries from a user-provided file, one per line."""
    proxies: list[ProxyServer] = []
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Proxy list file not found: {file_path}")

    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            if not line.startswith("http"):
                line = f"http://{line}"
            proxies.append(ProxyServer(address=line, source="user_provided"))
    return proxies


async def fetch_custom_service(service_url: str) -> list[ProxyServer]:
    """S14: Fetch proxy entries from a custom API service."""
    proxies: list[ProxyServer] = []
    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.get(service_url)
        resp.raise_for_status()
        data = resp.json()
        # Expect a JSON array of strings or objects with an "address" field
        if isinstance(data, list):
            for item in data:
                addr = item if isinstance(item, str) else item.get("address", "")
                if addr:
                    if not addr.startswith("http"):
                        addr = f"http://{addr}"
                    proxies.append(ProxyServer(address=addr, source="user_provided"))
    return proxies


async def health_check_proxies(proxies: list[ProxyServer], timeout: float = 5.0) -> list[ProxyServer]:
    """S15: Test each proxy with a timeout connection. Return only alive ones."""
    alive: list[ProxyServer] = []
    test_url = "https://httpbin.org/ip"

    for proxy in proxies:
        try:
            async with httpx.AsyncClient(proxy=proxy.address, timeout=timeout) as client:
                resp = await client.get(test_url)
                if resp.status_code == 200:
                    proxy.is_alive = True
                    alive.append(proxy)
                else:
                    proxy.is_alive = False
        except Exception:
            proxy.is_alive = False

    return alive


# Module-level state for round-robin
_rr_index: int = 0


def select_proxy(
    alive_proxies: list[ProxyServer],
    strategy: str = "round_robin",
    last_used: str | None = None,
) -> ProxyServer | None:
    """S16: Select next proxy per rotation strategy."""
    global _rr_index

    if not alive_proxies:
        return None

    if strategy == "random":
        candidates = [p for p in alive_proxies if p.address != last_used] if last_used else alive_proxies
        if not candidates:
            candidates = alive_proxies
        chosen = random.choice(candidates)
    else:  # round_robin
        _rr_index = _rr_index % len(alive_proxies)
        chosen = alive_proxies[_rr_index]
        _rr_index = (_rr_index + 1) % len(alive_proxies)
        # Skip if same as last used and pool allows
        if chosen.address == last_used and len(alive_proxies) > 1:
            chosen = alive_proxies[_rr_index]
            _rr_index = (_rr_index + 1) % len(alive_proxies)

    chosen.last_used_at = datetime.now()
    return chosen
